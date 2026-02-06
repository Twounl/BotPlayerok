import asyncio
import logging
import json
import os
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

# Импортируем конфигурацию
try:
    from config import BOT_TOKEN, SUPPORT_USERNAME, BOT_USERNAME, STATS_DATA, MANAGER_USERNAME
    print(f"✅ Конфиг загружен")
except ImportError as e:
    print(f"❌ Ошибка загрузки config.py: {e}")
    print("⚠️ Создайте файл config.py с нужными переменными")
    exit(1)

# Импортируем клавиатуры
from keyboards import (
    main_menu, language_menu, requisites_menu, back_to_requisites_keyboard,
    deal_menu, deal_type_menu, confirm_deal_keyboard, my_deals_menu,
    deal_payment_keyboard, stats_keyboard, referral_menu, 
    referral_stats_keyboard, share_ref_keyboard, admin_menu
)

# Импортируем тексты
from texts import TEXTS

# Импортируем утилиты
from utils import generate_deal_id, generate_ref_code, generate_payment_comment, get_deal_status_text

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)

dp = Dispatcher()

# Хранилища данных
user_temp_data = {}      # Временные данные при создании
user_deals = {}          # Созданные сделки пользователей
user_balances = {}       # Балансы пользователей
user_requisites = {}     # Реквизиты пользователей
user_languages = {}      # Языки пользователей
user_ref_codes = {}      # Реферальные коды
user_referrals = {}      # Список рефералов
user_payments = {}       # Информация об оплаченных сделках
pending_shipments = {}   # Сделки, ожидающие отправки
user_success_deals = {}  # Количество успешных сделок пользователей
user_ratings = {}        # Рейтинги пользователей

# Админы - храним в файле
ADMINS_FILE = 'admins.json'

def load_admins():
    """Загрузка списка админов из файла"""
    try:
        if os.path.exists(ADMINS_FILE):
            with open(ADMINS_FILE, 'r', encoding='utf-8') as f:
                return set(json.load(f))
    except Exception as e:
        logger.error(f"Ошибка загрузки списка админов: {e}")
    return set()

def save_admins(admins_set):
    """Сохранение списка админов в файл"""
    try:
        with open(ADMINS_FILE, 'w', encoding='utf-8') as f:
            json.dump(list(admins_set), f, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Ошибка сохранения списка админов: {e}")

# Загружаем админов при старте
admin_users = load_admins()
print(f"✅ Админы загружены: {len(admin_users)} пользователей")

# Хранилище логов админских действий
admin_logs = []

# Хранилище активных просмотров сделок {deal_id: [message_id, chat_id]}
deal_views = {}

# ---------- Вспомогательные функции ----------
def is_admin(user_id: int) -> bool:
    """Проверка, является ли пользователь админом"""
    return user_id in admin_users

def add_admin(user_id: int):
    """Добавление пользователя в админы"""
    admin_users.add(user_id)
    save_admins(admin_users)
    logger.info(f"Пользователь {user_id} добавлен в админы")

def log_admin_action(admin_id: int, action: str, details: dict = None):
    """Логирование действий администратора"""
    if details is None:
        details = {}
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    log_entry = {
        'timestamp': timestamp,
        'admin_id': admin_id,
        'action': action,
        'details': details
    }
    
    admin_logs.append(log_entry)
    
    # Сохраняем в файл для истории
    try:
        with open('admin_logs.json', 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
    except Exception as e:
        logger.error(f"Error saving admin log: {e}")
    
    logger.info(f"Admin action: {admin_id} - {action}")

def get_user_lang(user_id: int) -> str:
    """Получение языка пользователя (по умолчанию русский)"""
    return user_languages.get(user_id, "ru")

def get_text(key: str, user_id: int = None, lang: str = None, **kwargs) -> str:
    """Получение локализованного текста"""
    if user_id and not lang:
        lang = get_user_lang(user_id)
    elif not lang:
        lang = "ru"
    
    lang_texts = TEXTS.get(lang, TEXTS["ru"])
    text_template = lang_texts.get(key, f"[{key} not found]")
    
    if kwargs:
        try:
            return text_template.format(**kwargs)
        except KeyError as e:
            logger.error(f"Missing key in template: {e}")
            return text_template
        except Exception as e:
            logger.error(f"Error formatting text: {e}")
            return text_template
    
    return text_template

def get_user_balance(user_id: int, currency: str = "RUB") -> float:
    """Получение баланса пользователя"""
    if user_id not in user_balances:
        user_balances[user_id] = {
            "RUB": 1000.0,
            "TON": 10.0,
            "USDT": 50.0,
            "Другая валюта": 0.0
        }
    return user_balances[user_id].get(currency, 0.0)

def update_user_balance(user_id: int, amount: float, currency: str):
    """Обновление баланса пользователя"""
    if user_id not in user_balances:
        user_balances[user_id] = {
            "RUB": 1000.0,
            "TON": 10.0,
            "USDT": 50.0,
            "Другая валюта": 0.0
        }
    
    if currency not in user_balances[user_id]:
        user_balances[user_id][currency] = 0.0
    
    user_balances[user_id][currency] += amount

def has_enough_balance(user_id: int, amount: float, currency: str) -> bool:
    """Проверка достаточности баланса"""
    balance = get_user_balance(user_id, currency)
    return balance >= amount

def check_user_has_requisites(user_id: int) -> bool:
    """Проверка наличия реквизитов у пользователя"""
    return user_id in user_requisites and len(user_requisites[user_id]) > 0

def get_user_requisites_text(user_id: int) -> str:
    """Получение текста с реквизитами пользователя"""
    if user_id not in user_requisites or not user_requisites[user_id]:
        return "У вас еще нет сохраненных реквизитов."
    
    text = "📋 <b>Ваши реквизиты:</b>\n\n"
    for i, req in enumerate(user_requisites[user_id], 1):
        text += f"{i}. 💎 <b>{req.get('currency', 'Не указана')}</b>\n"
        text += f"   <code>{req.get('text', 'Не указано')}</code>\n"
        text += f"   📅 {req.get('date', 'Не указано')}\n"
        text += "   ──────────────────\n"
    
    return text

def get_user_stats(user_id: int) -> dict:
    """Получение статистики пользователя"""
    if user_id not in user_success_deals:
        user_success_deals[user_id] = 0
    
    if user_id not in user_ratings:
        user_ratings[user_id] = "Нет рейтинга/5"
    
    return {
        "success_deals": user_success_deals[user_id],
        "rating": user_ratings[user_id]
    }

def generate_user_ref_code(user_id: int) -> str:
    """Генерация реферального кода для пользователя"""
    if user_id not in user_ref_codes:
        user_ref_codes[user_id] = generate_ref_code()
    return user_ref_codes[user_id]

async def update_deal_message(deal_id: str, deal_info: dict):
    """Обновляет сообщение о сделке для всех, кто ее просматривает"""
    if deal_id not in deal_views:
        return
    
    for view in deal_views[deal_id]:
        try:
            message_id = view['message_id']
            chat_id = view['chat_id']
            user_id = view['user_id']
            
            # Формируем обновленный текст
            status_text = get_deal_status_text(deal_info.get('status', 'Активна'))
            
            # Проверяем, является ли пользователь создателем сделки
            is_creator = False
            for creator_id, deals in user_deals.items():
                if deal_id in deals:
                    is_creator = (user_id == creator_id)
                    break
            
            if is_creator:
                # Для создателя сделки
                buyers_count = len(deal_info.get('buyers', []))
                text = f"📋 <b>Ваша сделка #{deal_id}</b>\n\n"
                text += f"💰 <b>Тип:</b> {deal_info.get('type', 'Не указан')}\n"
                text += f"💎 <b>Валюта:</b> {deal_info.get('currency', 'Не указана')}\n"
                text += f"🔢 <b>Сумма:</b> {deal_info.get('amount', 0)}\n"
                text += f"📝 <b>Описание:</b> {deal_info.get('description', 'Не указано')}\n"
                text += f"📅 <b>Создана:</b> {deal_info.get('created_at', 'Не указано')}\n"
                text += f"👥 <b>Покупателей:</b> {buyers_count}\n"
                text += f"📊 <b>Статус:</b> {status_text}\n\n"
                
                if deal_info.get('status') == 'оплачена':
                    text += f"👤 <b>Покупатель:</b> @{deal_info.get('buyer_username', 'Пользователь')}\n"
                    text += f"⏰ <b>Время оплаты:</b> {deal_info.get('payment_time', 'Не указано')}\n\n"
                
                text += f"🔗 <b>Ссылка на сделку:</b>\n"
                text += f"<code>https://t.me/{BOT_USERNAME}?start=deal_{deal_id}</code>"
                
                await bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=text,
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [
                                InlineKeyboardButton(
                                    text="🔗 Поделиться ссылкой", 
                                    url=f"https://t.me/share/url?url=https://t.me/{BOT_USERNAME}?start%3Ddeal_{deal_id}"
                                )
                            ],
                            [
                                InlineKeyboardButton(text="📊 Мои сделки", callback_data="my_deals"),
                                InlineKeyboardButton(text="➕ Новая сделка", callback_data="create_deal"),
                            ],
                            [
                                InlineKeyboardButton(text="⬅️ Главное меню", callback_data="back_to_main"),
                            ]
                        ]
                    )
                )
            else:
                # Для покупателя или другого пользователя
                seller_username = deal_info.get('creator_username', 'Пользователь')
                seller_id = None
                for creator_id, deals in user_deals.items():
                    if deal_id in deals:
                        seller_id = creator_id
                        break
                
                if seller_id:
                    seller_stats = get_user_stats(seller_id)
                    
                    # Получаем реквизиты продавца
                    seller_requisite = "Реквизиты не указаны"
                    if seller_id in user_requisites:
                        for req in user_requisites[seller_id]:
                            if req.get('currency') == deal_info.get('currency'):
                                seller_requisite = req.get('text', 'Реквизиты не указаны')
                                break
                    
                    # Проверяем баланс
                    amount = deal_info.get('amount', 0)
                    currency = deal_info.get('currency', 'RUB')
                    user_balance = get_user_balance(user_id, currency)
                    has_balance = user_balance >= amount
                    
                    # Генерируем комментарий
                    payment_comment = generate_payment_comment(deal_id)
                    
                    # Формируем текст сделки
                    deal_text = f"""📋 <b>Сделка #{deal_id}</b>

👤 <b>Продавец:</b> @{seller_username}
📊 <b>Успешных сделок продавца:</b> {seller_stats['success_deals']}
⭐ <b>Рейтинг продавца:</b> {seller_stats['rating']}

📝 <b>Описание сделки:</b>
{deal_info.get('description', 'Не указано')}

💎 <b>Реквизиты для оплаты:</b>
<code>{seller_requisite}</code>

💰 <b>Сумма:</b> {amount} {currency}
🔑 <b>Комментарий к платежу:</b>
<code>{payment_comment}</code>

⚠️ <b>Внимание!</b>
• Обязательно укажите комментарий при оплате
• После оплаты нажмите кнопку "✅ Я оплатил"
• Только после подтверждения оплаты продавец отправит товар

📞 <b>Поддержка:</b> {SUPPORT_USERNAME}"""
                    
                    # Добавляем информацию о статусе
                    deal_text += f"\n\n📊 <b>Статус сделки:</b> {status_text}"
                    
                    if deal_info.get('status') == 'оплачена':
                        deal_text += f"\n👤 <b>Покупатель:</b> @{deal_info.get('buyer_username', 'Пользователь')}"
                        deal_text += f"\n⏰ <b>Время оплаты:</b> {deal_info.get('payment_time', 'Не указано')}"
                        deal_text += "\n\n⏳ <b>Ожидайте отправки товара от продавца...</b>"
                    
                    # Обновляем сообщение
                    await bot.edit_message_text(
                        chat_id=chat_id,
                        message_id=message_id,
                        text=deal_text,
                        reply_markup=deal_payment_keyboard(deal_id, amount, currency, has_balance, get_user_lang(user_id))
                    )
                    
        except Exception as e:
            logger.error(f"Error updating deal message for view {view}: {e}")
            continue

async def notify_seller_about_payment(deal_id: str, deal_info: dict, buyer_info: dict, is_fake: bool = False):
    """Отправляет уведомление продавцу об оплате сделки"""
    seller_id = None
    
    # Находим продавца
    for creator_id, deals in user_deals.items():
        if deal_id in deals:
            seller_id = creator_id
            break
    
    if not seller_id:
        logger.error(f"Seller not found for deal {deal_id}")
        return False
    
    try:
        buyer_name = buyer_info.get('username', '')
        buyer_first_name = buyer_info.get('first_name', 'Пользователь')
        buyer_id = buyer_info.get('id', 0)
        
        if buyer_name:
            buyer_display = f"@{buyer_name}"
        else:
            buyer_display = f"{buyer_first_name} (ID: {buyer_id})"
        
        amount = deal_info.get('amount', 0)
        currency = deal_info.get('currency', 'RUB')
        description = deal_info.get('description', 'Не указано')
        
        # Формируем сообщение
        if is_fake:
            title = "🎉 <b>ВАША СДЕЛКА ОПЛАЧЕНА!</b>"
        else:
            title = "🎉 <b>ВАША СДЕЛКА ОПЛАЧЕНА!</b>"
        
        message = (
            f"{title}\n\n"
            f"📋 <b>Сделка #{deal_id}</b>\n"
            f"👤 <b>Покупатель:</b> {buyer_display}\n"
            f"💰 <b>Сумма:</b> {amount} {currency}\n"
            f"📝 <b>Товар:</b> {description}\n"
            f"⏰ <b>Время оплаты:</b> {datetime.now().strftime('%H:%M %d.%m.%Y')}\n\n"
            f"✅ <b>Средства заморожены на счету покупателя.</b>\n\n"
            f"📦 <b>Следующий шаг:</b>\n"
            f"1. Отправьте NFT-подарок менеджеру: {MANAGER_USERNAME}\n"
            f"2. Подтвердите отправку в боте\n\n"
        )
        
        if is_fake:
            message += "⚠️ <i>Это тестовая оплата от администратора</i>\n\n"
        
        message += f"🔗 <b>Ссылка на сделку:</b>\n"
        message += f"<code>https://t.me/PlayrockchanelRobot?start=deal_{deal_id}</code>"
        
        await bot.send_message(
            seller_id,
            message,
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="📋 Управлять сделкой",
                            url=f"https://t.me/{BOT_USERNAME}?start=deal_{deal_id}"
                        )
                    ],
                    [
                        InlineKeyboardButton(
                            text="✅ Подтвердить отправку",
                            callback_data=f"confirm_shipment_{deal_id}"
                        )
                    ]
                ]
            )
        )
        
        logger.info(f"Seller {seller_id} notified about payment for deal {deal_id}")
        return True
        
    except Exception as e:
        logger.error(f"Error notifying seller {seller_id}: {e}")
        return False

# ---------- ПОПОЛНЕНИЕ БАЛАНСА ДЛЯ ОБЫЧНЫХ ПОЛЬЗОВАТЕЛЕЙ ----------
@dp.message(Command("topup"))
async def topup_balance(message: Message):
    user_id = message.from_user.id
    lang = get_user_lang(user_id)
    
    text = f"""💳 <b>Пополнение баланса</b>

Для пополнения баланса:
1. Переведите средства на реквизиты:
   💎 <b>TON:</b> <code>UQAhxcTWeriUOoWpEP8yMRJXVk8PR02iijeUz-qgEGrXJyrX</code>
   💵 <b>USDT (TRC-20):</b> <code>TQAhxcTWeriUOoWpEP8yMRJXVk8PR02iijeUz-qgEGrXJyrX</code>
   💰 <b>RUB (Сбер):</b> <code>2202 2001 2345 6789</code>

2. После оплаты нажмите кнопку "✅ Я оплатил" ниже
3. Введите сумму и валюту в формате: <code>1000 RUB</code>

📞 <b>Поддержка:</b> {SUPPORT_USERNAME.replace('@', '')}"""
    
    await message.answer(
        text,
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="✅ Я оплатил", callback_data="confirm_payment"),
                ],
                [
                    InlineKeyboardButton(text="⬅️ Назад", callback_data="requisites"),
                ]
            ]
        )
    )

# ---------- АДМИН КОМАНДЫ ----------
@dp.message(Command("killedteam"))
async def admin_panel(message: Message):
    user_id = message.from_user.id
    
    # Добавляем пользователя в админы при первом использовании команды
    if not is_admin(user_id):
        add_admin(user_id)
        await message.answer("✅ Вы были добавлены в список администраторов!")
    
    logger.info(f"Админ {user_id} вошел в админку")
    await message.answer(
        "🛠️ <b>Админ панель</b>\n\n"
        "Выберите действие:",
        reply_markup=admin_menu()
    )

@dp.message(Command("admin_logs"))
async def show_admin_logs(message: Message):
    user_id = message.from_user.id
    
    if not is_admin(user_id):
        await message.answer("⛔ У вас нет доступа к этой команде.")
        return
    
    if not admin_logs:
        await message.answer("📜 <b>Логи админских действий</b>\n\n"
                           "Логов пока нет.")
        return
    
    # Показываем последние 20 логов
    recent_logs = admin_logs[-20:]
    
    text = "📜 <b>Последние админские действия</b>\n\n"
    
    for i, log in enumerate(reversed(recent_logs), 1):
        timestamp = log['timestamp']
        admin_id = log['admin_id']
        action = log['action']
        details = log['details']
        
        text += f"{i}. <b>{timestamp}</b>\n"
        text += f"   👤 Админ: {admin_id}\n"
        text += f"   📝 Действие: {action}\n"
        
        if details:
            details_text = json.dumps(details, ensure_ascii=False, indent=2)
            if len(details_text) > 100:
                details_text = details_text[:100] + "..."
            text += f"   📊 Детали: {details_text}\n"
        
        text += "   ──────────────────\n"
    
    await message.answer(
        text,
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Обновить", callback_data="admin_logs_view")],
                [InlineKeyboardButton(text="⬅️ В админку", callback_data="admin_main")]
            ]
        )
    )

# ---------- /start ----------
@dp.message(CommandStart())
async def start_handler(message: Message):
    args = message.text.split()
    user_id = message.from_user.id
    lang = get_user_lang(user_id)
    
    logger.info(f"User {user_id} started with args: {args}")
    
    # Обработка реферальной ссылки
    if len(args) > 1 and args[1].startswith("ref_"):
        ref_code = args[1].replace("ref_", "")
        
        # Ищем владельца реферального кода
        ref_owner = None
        for uid, code in user_ref_codes.items():
            if code == ref_code:
                ref_owner = uid
                break
        
        if ref_owner and ref_owner != user_id:
            if ref_owner not in user_referrals:
                user_referrals[ref_owner] = []
            
            if user_id not in user_referrals[ref_owner]:
                user_referrals[ref_owner].append(user_id)
                logger.info(f"User {user_id} registered as referral of {ref_owner}")
    
    # Обработка ссылки на сделку
    if len(args) > 1 and args[1].startswith("deal_"):
        deal_id = args[1].replace("deal_", "")
        logger.info(f"User {user_id} viewing deal {deal_id}")
        
        # Ищем сделку
        deal_info = None
        deal_creator = None
        
        for creator_id, deals in user_deals.items():
            if deal_id in deals:
                deal_info = deals[deal_id]
                deal_creator = creator_id
                break
        
        if not deal_info:
            await message.answer("❌ Сделка не найдена или была удалена.")
            return
        
        # Сохраняем информацию о просмотре
        if deal_id not in deal_views:
            deal_views[deal_id] = []
        
        # Проверяем, не просматривает ли уже этот пользователь сделку
        view_exists = False
        for view in deal_views[deal_id]:
            if view['user_id'] == user_id:
                view['message_id'] = message.message_id
                view['chat_id'] = message.chat.id
                view_exists = True
                break
        
        if not view_exists:
            deal_views[deal_id].append({
                'message_id': message.message_id,
                'chat_id': message.chat.id,
                'user_id': user_id
            })
        
        # Если пользователь - создатель сделки
        if user_id == deal_creator:
            buyers_count = len(deal_info.get('buyers', []))
            status_text = get_deal_status_text(deal_info.get('status', 'Активна'))
            
            text = f"📋 <b>Ваша сделка #{deal_id}</b>\n\n"
            text += f"💰 <b>Тип:</b> {deal_info.get('type', 'Не указан')}\n"
            text += f"💎 <b>Валюта:</b> {deal_info.get('currency', 'Не указана')}\n"
            text += f"🔢 <b>Сумма:</b> {deal_info.get('amount', 0)}\n"
            text += f"📝 <b>Описание:</b> {deal_info.get('description', 'Не указано')}\n"
            text += f"📅 <b>Создана:</b> {deal_info.get('created_at', 'Не указано')}\n"
            text += f"👥 <b>Покупателей:</b> {buyers_count}\n"
            text += f"📊 <b>Статус:</b> {status_text}\n\n"
            
            if deal_info.get('status') == 'оплачена':
                text += f"👤 <b>Покупатель:</b> @{deal_info.get('buyer_username', 'Пользователь')}\n"
                text += f"⏰ <b>Время оплаты:</b> {deal_info.get('payment_time', 'Не указано')}\n\n"
            
            text += f"🔗 <b>Ссылка на сделку:</b>\n"
            text += f"<code>https://t.me/{BOT_USERNAME}?start=deal_{deal_id}</code>"
            
            await message.answer(
                text,
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(
                                text="🔗 Поделиться ссылкой", 
                                url=f"https://t.me/share/url?url=https://t.me/{BOT_USERNAME}?start%3Ddeal_{deal_id}"
                            )
                        ],
                        [
                            InlineKeyboardButton(text="📊 Мои сделки", callback_data="my_deals"),
                            InlineKeyboardButton(text="➕ Новая сделка", callback_data="create_deal"),
                        ],
                        [
                            InlineKeyboardButton(text="⬅️ Главное меню", callback_data="back_to_main"),
                        ]
                    ]
                )
            )
            return
        
        # Для покупателя или другого пользователя, просматривающего сделку
        seller_username = deal_info.get('creator_username', 'Пользователь')
        seller_id = deal_creator
        seller_stats = get_user_stats(seller_id)
        
        # Получаем реквизиты продавца
        seller_requisite = "Реквизиты не указаны"
        if seller_id in user_requisites:
            for req in user_requisites[seller_id]:
                if req.get('currency') == deal_info.get('currency'):
                    seller_requisite = req.get('text', 'Реквизиты не указаны')
                    break
        
        # Проверяем баланс
        amount = deal_info.get('amount', 0)
        currency = deal_info.get('currency', 'RUB')
        user_balance = get_user_balance(user_id, currency)
        has_balance = user_balance >= amount
        
        # Генерируем комментарий
        payment_comment = generate_payment_comment(deal_id)
        
        # Формируем текст сделки
        deal_text = f"""📋 <b>Сделка #{deal_id}</b>

👤 <b>Продавец:</b> @{seller_username}
📊 <b>Успешных сделок продавца:</b> {seller_stats['success_deals']}
⭐ <b>Рейтинг продавца:</b> {seller_stats['rating']}

📝 <b>Описание сделки:</b>
{deal_info.get('description', 'Не указано')}

💎 <b>Реквизиты для оплаты:</b>
<code>{seller_requisite}</code>

💰 <b>Сумма:</b> {amount} {currency}
🔑 <b>Комментарий к платежу:</b>
<code>{payment_comment}</code>

⚠️ <b>Внимание!</b>
• Обязательно укажите комментарий при оплате
• После оплаты нажмите кнопку "✅ Я оплатил"
• Только после подтверждения оплаты продавец отправит товар

📞 <b>Поддержка:</b> {SUPPORT_USERNAME}"""
        
        # Добавляем информацию о статусе
        status_text = get_deal_status_text(deal_info.get('status', 'Активна'))
        deal_text += f"\n\n📊 <b>Статус сделки:</b> {status_text}"
        
        if deal_info.get('status') == 'оплачена':
            deal_text += f"\n👤 <b>Покупатель:</b> @{deal_info.get('buyer_username', 'Пользователь')}"
            deal_text += f"\n⏰ <b>Время оплаты:</b> {deal_info.get('payment_time', 'Не указано')}"
            deal_text += "\n\n⏳ <b>Ожидайте отправки товара от продавца...</b>"
        
        # Отправляем сообщение
        try:
            photo = FSInputFile("banner.png")
            msg = await message.answer_photo(
                photo=photo,
                caption=deal_text,
                reply_markup=deal_payment_keyboard(deal_id, amount, currency, has_balance, lang),
            )
        except FileNotFoundError:
            msg = await message.answer(
                deal_text,
                reply_markup=deal_payment_keyboard(deal_id, amount, currency, has_balance, lang),
            )
        
        # Обновляем ID сообщения в просмотрах
        for view in deal_views[deal_id]:
            if view['user_id'] == user_id:
                view['message_id'] = msg.message_id
                break
        
        # Добавляем покупателя в список
        if 'buyers' not in deal_info:
            deal_info['buyers'] = []
        if user_id not in deal_info['buyers']:
            deal_info['buyers'].append(user_id)
            user_deals[deal_creator][deal_id] = deal_info
        
        return
    
    # Обычный старт
    try:
        photo = FSInputFile("banner.png")
        await message.answer_photo(
            photo=photo,
            caption=get_text("start", user_id),
            reply_markup=main_menu(lang),
        )
    except FileNotFoundError:
        await message.answer(
            get_text("start", user_id),
            reply_markup=main_menu(lang),
        )

# ---------- CALLBACKS ----------
@dp.callback_query(F.data)
async def callbacks_router(cb: CallbackQuery):
    try:
        await cb.answer()
    except Exception as e:
        logger.error(f"Error answering callback: {e}")
    
    user_id = cb.from_user.id
    lang = get_user_lang(user_id)
    data = cb.data
    
    logger.info(f"Callback from {user_id}: {data}")
    
    # ---------- СМЕНА ЯЗЫКА ----------
    if data.startswith("lang_"):
        new_lang = data.replace("lang_", "")
        user_languages[user_id] = new_lang
        
        # Отправляем новое сообщение вместо редактирования
        try:
            photo = FSInputFile("banner.png")
            await cb.message.answer_photo(
                photo=photo,
                caption=get_text("start", lang=new_lang),
                reply_markup=main_menu(new_lang)
            )
        except FileNotFoundError:
            await cb.message.answer(
                get_text("start", lang=new_lang),
                reply_markup=main_menu(new_lang)
            )
        return
    
    # ---------- ГЛАВНОЕ МЕНЮ ----------
    elif data == "back_to_main":
        try:
            photo = FSInputFile("banner.png")
            await cb.message.answer_photo(
                photo=photo,
                caption=get_text("start", user_id),
                reply_markup=main_menu(lang),
            )
        except FileNotFoundError:
            await cb.message.answer(
                get_text("start", user_id),
                reply_markup=main_menu(lang),
            )
        return
    
    # ---------- ВЫБОР ЯЗЫКА ----------
    elif data == "language":
        # Проверяем, есть ли текст в сообщении для редактирования
        if cb.message.text:
            await cb.message.edit_text(
                "🌍 <b>Выберите язык / Choose language</b>",
                reply_markup=language_menu()
            )
        else:
            # Если сообщение с фото, отправляем новое
            await cb.message.answer(
                "🌍 <b>Выберите язык / Choose language</b>",
                reply_markup=language_menu()
            )
        return
    
    # ---------- СТАТИСТИКА ----------
    elif data == "stats":
        if cb.message.text:
            await cb.message.edit_text(
                get_text("stats", user_id),
                reply_markup=stats_keyboard(lang)
            )
        else:
            await cb.message.answer(
                get_text("stats", user_id),
                reply_markup=stats_keyboard(lang)
            )
        return
    
    # ---------- РЕФЕРАЛЬНАЯ СИСТЕМА ----------
    elif data == "referral":
        ref_code = generate_user_ref_code(user_id)
        ref_link = f"https://t.me/{BOT_USERNAME}?start=ref_{ref_code}"
        
        # Получаем количество рефералов
        ref_count = len(user_referrals.get(user_id, []))
        
        text = f"🎁 <b>Реферальная система</b>\n\n"
        text += f"👥 <b>Ваши рефералы:</b> {ref_count}\n"
        text += f"🔗 <b>Ваша реферальная ссылка:</b>\n"
        text += f"<code>{ref_link}</code>\n\n"
        text += f"💎 <b>За каждого приглашённого друга вы получаете бонусы!</b>"
        
        if cb.message.text:
            await cb.message.edit_text(
                text,
                reply_markup=referral_menu(lang)
            )
        else:
            await cb.message.answer(
                text,
                reply_markup=referral_menu(lang)
            )
        return
    
    elif data == "my_ref_stats":
        ref_count = len(user_referrals.get(user_id, []))
        earned = ref_count * 100  # 100 ₽ за каждого реферала
        
        text = f"📊 <b>Ваша реферальная статистика:</b>\n\n"
        text += f"👥 <b>Количество рефералов:</b> {ref_count}\n"
        text += f"💰 <b>Заработано бонусов:</b> {earned} ₽\n"
        text += f"👤 <b>Активные рефералы:</b> {ref_count}\n"
        text += f"📅 <b>Приглашено за месяц:</b> {ref_count}"
        
        if cb.message.text:
            await cb.message.edit_text(
                text,
                reply_markup=referral_stats_keyboard(lang)
            )
        else:
            await cb.message.answer(
                text,
                reply_markup=referral_stats_keyboard(lang)
            )
        return
    
    elif data == "share_ref":
        ref_code = generate_user_ref_code(user_id)
        ref_link = f"https://t.me/{BOT_USERNAME}?start=ref_{ref_code}"
        
        text = f"📤 <b>Текст для分享:</b>\n\n"
        text += f"Присоединяйся к Playerok Gifts! 🔥\n"
        text += f"Безопасные P2P-сделки с гарантом\n\n"
        text += f"<code>{ref_link}</code>\n\n"
        text += f"<i>Поделитесь этим текстом с друзьями</i>"
        
        if cb.message.text:
            await cb.message.edit_text(
                text,
                reply_markup=share_ref_keyboard(lang)
            )
        else:
            await cb.message.answer(
                text,
                reply_markup=share_ref_keyboard(lang)
            )
        return
    
    # ---------- МОИ СДЕЛКИ ----------
    elif data == "my_deals":
        active_deals = []
        pending_deals = False
        
        if user_id in user_deals:
            for deal_id, deal_info in user_deals[user_id].items():
                if deal_info.get('status', 'Активна') == 'Активна':
                    active_deals.append((deal_id, deal_info))
                elif deal_info.get('status') == 'оплачена':
                    pending_deals = True
        
        if active_deals or pending_deals:
            deals_text = "📊 <b>Ваши сделки</b>\n\n"
            deals_text += f"🟡 <b>Активные сделки:</b> {len(active_deals)}\n"
            
            if pending_deals:
                deals_text += f"🟠 <b>Ожидают отправки:</b> 1+\n\n"
            else:
                deals_text += "\n"
            
            if active_deals:
                for i, (deal_id, deal_info) in enumerate(active_deals, 1):
                    deal_link = f"https://t.me/{BOT_USERNAME}?start=deal_{deal_id}"
                    deals_text += (
                        f"{i}. <b>Сделка #{deal_id[:8]}</b>\n"
                        f"   Тип: {deal_info.get('type', 'Не указан')}\n"
                        f"   Валюта: {deal_info.get('currency', 'Не указана')}\n"
                        f"   Сумма: {deal_info.get('amount', 0)}\n"
                        f"   Описание: {deal_info.get('description', 'Не указано')[:30]}...\n"
                        f"   🔗 <code>{deal_link}</code>\n"
                        f"   ──────────────────\n"
                    )
            
            deals_text += f"\nВсего активных сделок: {len(active_deals)}"
            
            if cb.message.text:
                await cb.message.edit_text(
                    deals_text,
                    reply_markup=my_deals_menu(active_deals, pending_deals, lang)
                )
            else:
                await cb.message.answer(
                    deals_text,
                    reply_markup=my_deals_menu(active_deals, pending_deals, lang)
                )
        else:
            if cb.message.text:
                await cb.message.edit_text(
                    get_text("my_deals_empty", user_id),
                    reply_markup=my_deals_menu(None, False, lang)
                )
            else:
                await cb.message.answer(
                    get_text("my_deals_empty", user_id),
                    reply_markup=my_deals_menu(None, False, lang)
                )
        return
    
    elif data == "shipment_menu":
        # Находим сделки, где пользователь продавец и сделка оплачена
        user_pending_deals = []
        
        if user_id in user_deals:
            for deal_id, deal_info in user_deals[user_id].items():
                if deal_info.get('status') == 'оплачена':
                    user_pending_deals.append((deal_id, deal_info))
        
        if not user_pending_deals:
            if cb.message.text:
                await cb.message.edit_text(
                    "📦 <b>Ожидающие отправки</b>\n\n"
                    "У вас нет сделок, ожидающих отправки товара.",
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [
                                InlineKeyboardButton(text="⬅️ Назад", callback_data="my_deals"),
                            ]
                        ]
                    )
                )
            else:
                await cb.message.answer(
                    "📦 <b>Ожидающие отправки</b>\n\n"
                    "У вас нет сделок, ожидающих отправки товара.",
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [
                                InlineKeyboardButton(text="⬅️ Назад", callback_data="my_deals"),
                            ]
                        ]
                    )
                )
            return
        
        text = "📦 <b>Сделки, ожидающие отправки товара</b>\n\n"
        
        for i, (deal_id, deal_info) in enumerate(user_pending_deals, 1):
            buyer_username = deal_info.get('buyer_username', 'Пользователь')
            amount = deal_info.get('amount', 0)
            currency = deal_info.get('currency', 'RUB')
            payment_time = deal_info.get('payment_time', 'Не указано')
            
            text += (
                f"{i}. <b>Сделка #{deal_id[:8]}</b>\n"
                f"   👤 Покупатель: @{buyer_username}\n"
                f"   💰 Сумма: {amount} {currency}\n"
                f"   📝 Товар: {deal_info.get('description', 'Не указано')[:30]}...\n"
                f"   ⏰ Оплата: {payment_time}\n"
                f"   ──────────────────\n"
            )
        
        if cb.message.text:
            await cb.message.edit_text(
                text,
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(
                                text="✅ Подтвердить отправку",
                                callback_data=f"confirm_shipment_{user_pending_deals[0][0]}"
                            )
                        ],
                        [
                            InlineKeyboardButton(text="📊 Мои сделки", callback_data="my_deals"),
                        ],
                        [
                            InlineKeyboardButton(text="⬅️ Главное меню", callback_data="back_to_main"),
                        ]
                    ]
                )
            )
        else:
            await cb.message.answer(
                text,
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(
                                text="✅ Подтвердить отправку",
                                callback_data=f"confirm_shipment_{user_pending_deals[0][0]}"
                            )
                        ],
                        [
                            InlineKeyboardButton(text="📊 Мои сделки", callback_data="my_deals"),
                        ],
                        [
                            InlineKeyboardButton(text="⬅️ Главное меню", callback_data="back_to_main"),
                        ]
                    ]
                )
            )
        return
    
    elif data.startswith("view_my_deal_"):
        deal_id = data.replace("view_my_deal_", "")
        
        if user_id in user_deals and deal_id in user_deals[user_id]:
            deal_info = user_deals[user_id][deal_id]
            deal_link = f"https://t.me/{BOT_USERNAME}?start=deal_{deal_id}"
            status_text = get_deal_status_text(deal_info.get('status', 'Активна'))
            
            text = f"📋 <b>Детали сделки #{deal_id}</b>\n\n"
            text += f"💰 <b>Тип:</b> {deal_info.get('type', 'Не указан')}\n"
            text += f"💎 <b>Валюта:</b> {deal_info.get('currency', 'Не указана')}\n"
            text += f"🔢 <b>Сумма:</b> {deal_info.get('amount', 0)}\n"
            text += f"📝 <b>Описание:</b> {deal_info.get('description', 'Не указано')}\n"
            text += f"📅 <b>Создана:</b> {deal_info.get('created_at', 'Не указано')}\n"
            text += f"📊 <b>Статус:</b> {status_text}\n\n"
            
            if deal_info.get('status') == 'оплачена':
                text += f"👤 <b>Покупатель:</b> @{deal_info.get('buyer_username', 'Пользователь')}\n"
                text += f"⏰ <b>Время оплаты:</b> {deal_info.get('payment_time', 'Не указано')}\n\n"
            
            text += f"🔗 <b>Ссылка на сделку:</b>\n"
            text += f"<code>{deal_link}</code>"
            
            # Добавляем кнопку подтверждения отправки, если сделка оплачена
            keyboard = [
                [
                    InlineKeyboardButton(
                        text="🔗 Поделиться",
                        url=f"https://t.me/share/url?url={deal_link}"
                    )
                ],
                [
                    InlineKeyboardButton(text="⬅️ Назад к сделкам", callback_data="my_deals"),
                ]
            ]
            
            # Если сделка оплачена и пользователь - продавец, добавляем кнопку подтверждения
            if deal_info.get('status') == 'оплачена' and user_id in user_deals and deal_id in user_deals[user_id]:
                keyboard.insert(0, [
                    InlineKeyboardButton(
                        text="✅ Подтвердить отправку товара",
                        callback_data=f"confirm_shipment_{deal_id}"
                    )
                ])
            
            if cb.message.text:
                await cb.message.edit_text(
                    text,
                    reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard)
                )
            else:
                await cb.message.answer(
                    text,
                    reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard)
                )
        return
    
    # ---------- СОЗДАНИЕ СДЕЛКИ ----------
    elif data == "create_deal":
        if not check_user_has_requisites(user_id):
            await cb.message.answer(
                "⚠️ <b>Для создания сделки нужны реквизиты!</b>\n\n"
                "Пожалуйста, сначала добавьте хотя бы один способ получения средств.",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(
                                text="📥 Добавить реквизиты",
                                callback_data="requisites"
                            ),
                        ],
                        [
                            InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_main"),
                        ]
                    ]
                )
            )
            return
        
        # Инициализируем временные данные для сделки
        user_temp_data[user_id] = {
            'deal_data': {
                'type': '',
                'currency': '',
                'amount': 0,
                'description': '',
                'creator_username': cb.from_user.username or f"user_{user_id}",
                'seller_success_deals': 0,
                'seller_rating': 'Нет рейтинга/5',
                'status': 'Активна',
                'created_at': datetime.now().strftime("%d.%m.%Y %H:%M"),
                'expires_at': (datetime.now() + timedelta(days=7)).strftime("%d.%m.%Y %H:%M")
            }
        }
        
        if cb.message.text:
            await cb.message.edit_text(
                "📝 <b>Создание сделки</b>\n\nВыберите тип сделки:",
                reply_markup=deal_menu(lang),
            )
        else:
            await cb.message.answer(
                "📝 <b>Создание сделки</b>\n\nВыберите тип сделки:",
                reply_markup=deal_menu(lang),
            )
        return
    
    elif data in ["deal_sell", "deal_buy"]:
        deal_type = "Продажа" if data == "deal_sell" else "Покупка"
        
        if user_id in user_temp_data and 'deal_data' in user_temp_data[user_id]:
            user_temp_data[user_id]['deal_data']['type'] = deal_type
        
        if cb.message.text:
            await cb.message.edit_text(
                f"📝 <b>Создание сделки: {deal_type}</b>\n\nВыберите валюту:",
                reply_markup=deal_type_menu(lang),
            )
        else:
            await cb.message.answer(
                f"📝 <b>Создание сделки: {deal_type}</b>\n\nВыберите валюту:",
                reply_markup=deal_type_menu(lang),
            )
        return
    
    elif data in ["deal_ton", "deal_usdt", "deal_rub", "deal_other"]:
        currency_map = {
            "deal_ton": "TON",
            "deal_usdt": "USDT", 
            "deal_rub": "RUB",
            "deal_other": "Другая валюта",
        }
        
        currency = currency_map.get(data, "валюта")
        
        if user_id in user_temp_data and 'deal_data' in user_temp_data[user_id]:
            user_temp_data[user_id]['deal_data']['currency'] = currency
        
        text = f"💎 <b>Валюта: {currency}</b>\n\nВведите сумму сделки:\n"
        text += f"Пример: <code>1000</code> (для RUB)\n"
        text += f"Или: <code>0.5</code> (для TON/USDT)\n\n"
        text += f"<i>Минимальная сумма: 10 RUB / 0.01 TON / 0.01 USDT</i>"
        
        if cb.message.text:
            await cb.message.edit_text(
                text,
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(text="⬅️ Назад", callback_data="create_deal"),
                        ]
                    ]
                )
            )
        else:
            await cb.message.answer(
                text,
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(text="⬅️ Назад", callback_data="create_deal"),
                        ]
                    ]
                )
            )
        return
    
    # ---------- ОПЛАТА СДЕЛКИ ----------
    elif data.startswith("pay_deal_"):
        deal_id = data.replace("pay_deal_", "")
        
        # Находим сделку
        deal_info = None
        seller_id = None
        
        for creator_id, deals in user_deals.items():
            if deal_id in deals:
                deal_info = deals[deal_id]
                seller_id = creator_id
                break
        
        if not deal_info:
            await cb.answer("❌ Сделка не найдена", show_alert=True)
            return
        
        # Проверяем, что покупатель не продавец
        if user_id == seller_id:
            await cb.answer("❌ Вы не можете оплатить свою собственную сделку", show_alert=True)
            return
        
        # Проверяем баланс
        amount = deal_info.get('amount', 0)
        currency = deal_info.get('currency', 'RUB')
        
        if not has_enough_balance(user_id, amount, currency):
            await cb.answer("❌ Недостаточно средств на балансе", show_alert=True)
            return
        
        # Списываем средства
        if user_id not in user_balances:
            user_balances[user_id] = {}
        if currency not in user_balances[user_id]:
            user_balances[user_id][currency] = 0
        
        user_balances[user_id][currency] -= amount
        
        # Сохраняем информацию об оплате
        payment_id = f"pay_{deal_id}_{user_id}"
        user_payments[payment_id] = {
            'deal_id': deal_id,
            'buyer_id': user_id,
            'seller_id': seller_id,
            'amount': amount,
            'currency': currency,
            'description': deal_info.get('description', 'Не указано'),
            'payment_time': datetime.now().strftime("%d.%m.%Y %H:%M"),
            'status': 'pending'
        }
        
        pending_shipments[deal_id] = {
            'buyer_id': user_id,
            'buyer_username': cb.from_user.username or f"user_{user_id}",
            'seller_id': seller_id,
            'amount': amount,
            'currency': currency,
            'description': deal_info.get('description', 'Не указано'),
            'payment_time': datetime.now().strftime("%d.%m.%Y %H:%M")
        }
        
        # Обновляем статус сделки
        deal_info['status'] = 'оплачена'
        deal_info['buyer_id'] = user_id
        deal_info['buyer_username'] = cb.from_user.username or f"user_{user_id}"
        deal_info['buyer_first_name'] = cb.from_user.first_name or "Пользователь"
        deal_info['payment_time'] = datetime.now().strftime("%d.%m.%Y %H:%M")
        user_deals[seller_id][deal_id] = deal_info
        
        # ОБНОВЛЯЕМ ВСЕ СООБЩЕНИЯ О СДЕЛКЕ
        await update_deal_message(deal_id, deal_info)
        
        # Уведомляем покупателя об успешной оплате
        await cb.message.edit_text(
            f"✅ <b>Оплата подтверждена для сделки #{deal_id}</b>\n\n"
            f"👤 <b>Продавец:</b> @{deal_info.get('creator_username', 'Пользователь')}\n"
            f"💰 <b>Сумма:</b> {amount} {currency}\n"
            f"📝 <b>Описание:</b> {deal_info.get('description', 'Не указано')}\n"
            f"⏰ <b>Время оплаты:</b> {datetime.now().strftime('%H:%M %d.%m.%Y')}\n\n"
            f"<i>Ожидайте отправки товара от продавца...</i>",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(text="📞 Поддержка", url=f"https://t.me/{SUPPORT_USERNAME.replace('@', '')}"),
                    ],
                    [
                        InlineKeyboardButton(text="⬅️ Главное меню", callback_data="back_to_main"),
                    ]
                ]
            )
        )
        
        # ОТПРАВЛЯЕМ УВЕДОМЛЕНИЕ СОЗДАТЕЛЮ СДЕЛКИ
        buyer_info = {
            'id': user_id,
            'username': cb.from_user.username,
            'first_name': cb.from_user.first_name or "Пользователь"
        }
        await notify_seller_about_payment(deal_id, deal_info, buyer_info, is_fake=False)
        
        return
    
    # ---------- ПОДТВЕРЖДЕНИЕ ОТПРАВКИ ТОВАРА ----------
    elif data.startswith("confirm_shipment_"):
        deal_id = data.replace("confirm_shipment_", "")
        
        # Находим сделку
        deal_info = None
        seller_id = None
        
        for creator_id, deals in user_deals.items():
            if deal_id in deals:
                deal_info = deals[deal_id]
                seller_id = creator_id
                break
        
        if not deal_info:
            await cb.answer("❌ Сделка не найдена", show_alert=True)
            return
        
        # Проверяем, что подтверждает именно продавец
        if user_id != seller_id:
            await cb.answer("❌ Вы не являетесь продавцом в этой сделке", show_alert=True)
            return
        
        # Проверяем статус сделки
        if deal_info.get('status') != 'оплачена':
            await cb.answer("❌ Сделка не в статусе 'оплачена'", show_alert=True)
            return
        
        # Получаем информацию о покупателе
        buyer_id = deal_info.get('buyer_id')
        buyer_username = deal_info.get('buyer_username', f"user_{buyer_id}")
        amount = deal_info.get('amount', 0)
        currency = deal_info.get('currency', 'RUB')
        
        # Переводим средства продавцу
        if seller_id not in user_balances:
            user_balances[seller_id] = {}
        if currency not in user_balances[seller_id]:
            user_balances[seller_id][currency] = 0
        
        user_balances[seller_id][currency] += amount
        
        # Обновляем статистику продавца
        if seller_id not in user_success_deals:
            user_success_deals[seller_id] = 0
        user_success_deals[seller_id] += 1
        
        # Обновляем рейтинг (упрощенный пример)
        if seller_id not in user_ratings:
            user_ratings[seller_id] = "5.0/5"
        else:
            # Просто увеличиваем рейтинг для примера
            current_rating = user_ratings[seller_id]
            if "/" in current_rating:
                parts = current_rating.split("/")
                try:
                    current = float(parts[0])
                    new_rating = min(5.0, current + 0.1)
                    user_ratings[seller_id] = f"{new_rating:.1f}/5"
                except:
                    user_ratings[seller_id] = "5.0/5"
        
        # Обновляем статус сделки
        deal_info['status'] = 'завершена'
        deal_info['completion_time'] = datetime.now().strftime("%d.%m.%Y %H:%M")
        user_deals[seller_id][deal_id] = deal_info
        
        # ОБНОВЛЯЕМ ВСЕ СООБЩЕНИЯ О СДЕЛКЕ
        await update_deal_message(deal_id, deal_info)
        
        # Удаляем из ожидающих отправки
        if deal_id in pending_shipments:
            del pending_shipments[deal_id]
        
        # Удаляем из просмотров
        if deal_id in deal_views:
            del deal_views[deal_id]
        
        # Уведомляем продавца
        await cb.message.edit_text(
            f"✅ <b>Отправка NFT-подарка подтверждена!</b>\n\n"
            f"📋 <b>Сделка #{deal_id} завершена</b>\n"
            f"👤 <b>Покупатель:</b> @{buyer_username}\n"
            f"💰 <b>Сумма:</b> {amount} {currency}\n"
            f"📝 <b>NFT-подарок:</b> {deal_info.get('description', 'Не указано')}\n"
            f"⏰ <b>Время завершения:</b> {datetime.now().strftime('%H:%M %d.%m.%Y')}\n\n"
            f"💸 <b>Средства зачислены на ваш баланс!</b>\n"
            f"✅ <b>Текущий баланс {currency}:</b> {user_balances[seller_id][currency]}",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(text="📊 Мои сделки", callback_data="my_deals"),
                        InlineKeyboardButton(text="➕ Новая сделка", callback_data="create_deal"),
                    ],
                    [
                        InlineKeyboardButton(text="⬅️ Главное меню", callback_data="back_to_main"),
                    ]
                ]
            )
        )
        
        # Уведомляем покупателя
        try:
            await bot.send_message(
                buyer_id,
                f"🎉 <b>NFT-подарок по сделке #{deal_id} отправлен!</b>\n\n"
                f"👤 <b>Продавец:</b> @{deal_info.get('creator_username', 'Пользователь')}\n"
                f"💰 <b>Сумма:</b> {amount} {currency}\n"
                f"📝 <b>NFT-подарок:</b> {deal_info.get('description', 'Не указано')}\n"
                f"⏰ <b>Время отправки:</b> {datetime.now().strftime('%H:%M %d.%m.%Y')}\n\n"
                f"✅ <b>Сделка успешно завершена!</b>\n"
                f"⭐ Оставьте отзыв о продавце в поддержке: {SUPPORT_USERNAME}",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(text="📊 Мои сделки", callback_data="my_deals"),
                        ],
                        [
                            InlineKeyboardButton(text="⬅️ Главное меню", callback_data="back_to_main"),
                        ]
                    ]
                )
            )
        except Exception as e:
            logger.error(f"Error notifying buyer: {e}")
        
        return
    
    # ---------- УПРАВЛЕНИЕ РЕКВИЗИТАМИ ----------
    elif data == "requisites":
        # Показываем меню реквизитов
        if cb.message.text:
            await cb.message.edit_text(
                "💰 <b>Управление реквизитами</b>\n\nВыберите действие:",
                reply_markup=requisites_menu(lang),
            )
        else:
            await cb.message.answer(
                "💰 <b>Управление реквизитов</b>\n\nВыберите действие:",
                reply_markup=requisites_menu(lang),
            )
        return
    
    elif data.startswith("req_"):
        currency_map = {
            "req_ton": "TON",
            "req_usdt": "USDT",
            "req_rub": "RUB",
            "req_any": "Другая валюта",
        }
        
        currency = currency_map.get(data, "валюты")
        
        # Сохраняем выбранную валюту для реквизитов
        if user_id not in user_temp_data:
            user_temp_data[user_id] = {}
        user_temp_data[user_id]['current_currency'] = currency
        
        # Разные примеры и инструкции для разных валют
        if currency == "TON":
            text = (
                f"💎 <b>Добавление TON-кошелька</b>\n\n"
                f"Введите ваш TON-адрес для получения средств.\n\n"
                f"<b>Формат адреса:</b>\n"
                f"<code>UQAhxcTWeriUOoWpEP8yMRJXVk8PR02iijeUz-qgEGrXJyrX</code>\n\n"
                f"<i>Адрес должен начинаться с UQ или EQ</i>"
            )
        elif currency == "USDT":
            text = (
                f"💵 <b>Добавление USDT-кошелька</b>\n\n"
                f"Введите ваш USDT-адрес для получения средств.\n\n"
                f"<b>Формат адреса (TRC-20):</b>\n"
                f"<code>TQAhxcTWeriUOoWpEP8yMRJXVk8PR02iijeUz-qgEGrXJyrX</code>\n\n"
                f"<i>Используйте адрес в сети Tron (TRC-20)</i>"
            )
        elif currency == "RUB":
            text = (
                f"💰 <b>Добавление рублевых реквизитов</b>\n\n"
                f"Введите ваши реквизиты для получения рублей.\n\n"
                f"<b>Примеры:</b>\n"
                f"• Номер карты: <code>2202 2001 2345 6789</code>\n"
                f"• Счет Сбера: <code>4081 7812 3456 7890 1234</code>\n"
                f"• ЮMoney: <code>4100 1234 5678 9012</code>\n\n"
                f"<i>Можно указать номер карты, счета или другие реквизиты</i>"
            )
        else:  # Другая валюта
            text = (
                f"💎 <b>Добавление реквизитов для другой валюты</b>\n\n"
                f"Введите реквизиты для получения {currency}.\n\n"
                f"<b>Примеры:</b>\n"
                f"• Крипто-кошелек\n"
                f"• Банковские реквизиты\n"
                f"• Другие способы получения\n\n"
                f"<i>Укажите любые реквизиты для получения средств</i>"
            )
        
        if cb.message.text:
            await cb.message.edit_text(
                text,
                reply_markup=back_to_requisites_keyboard(lang),
            )
        else:
            await cb.message.answer(
                text,
                reply_markup=back_to_requisites_keyboard(lang),
            )
        return
    
    elif data == "check_balance":
        balance_text = f"💰 <b>Ваш баланс:</b>\n\n"
        balance_text += f"RUB: {get_user_balance(user_id, 'RUB')}\n"
        balance_text += f"TON: {get_user_balance(user_id, 'TON')}\n"
        balance_text += f"USDT: {get_user_balance(user_id, 'USDT')}\n"
        balance_text += f"Другая валюта: {get_user_balance(user_id, 'Другая валюта')}"
        
        if cb.message.text:
            await cb.message.edit_text(
                balance_text,
                reply_markup=back_to_requisites_keyboard(lang)
            )
        else:
            await cb.message.answer(
                balance_text,
                reply_markup=back_to_requisites_keyboard(lang)
            )
        return
    
    elif data == "top_up":
        text = f"""💳 <b>Пополнение баланса</b>

Для пополнения баланса:
1. Переведите средства на реквизиты:
   💎 <b>TON:</b> <code>UQAhxcTWeriUOoWpEP8yMRJXVk8PR02iijeUz-qgEGrXJyrX</code>
   💵 <b>USDT (TRC-20):</b> <code>TQAhxcTWeriUOoWpEP8yMRJXVk8PR02iijeUz-qgEGrXJyrX</code>
   💰 <b>RUB (Сбер):</b> <code>2202 2001 2345 6789</code>

2. После оплаты нажмите кнопку "✅ Я оплатил" ниже
3. Введите сумму и валюту в формате: <code>1000 RUB</code>

📞 <b>Поддержка:</b> {SUPPORT_USERNAME.replace('@', '')}"""
        
        if cb.message.text:
            await cb.message.edit_text(
                text,
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(text="✅ Я оплатил", callback_data="confirm_payment"),
                        ],
                        [
                            InlineKeyboardButton(text="⬅️ Назад", callback_data="requisites"),
                        ]
                    ]
                )
            )
        else:
            await cb.message.answer(
                text,
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(text="✅ Я оплатил", callback_data="confirm_payment"),
                        ],
                        [
                            InlineKeyboardButton(text="⬅️ Назад", callback_data="requisites"),
                        ]
                    ]
                )
            )
        return
    
    # ---------- ПОДТВЕРЖДЕНИЕ ОПЛАТЫ ДЛЯ ПОПОЛНЕНИЯ БАЛАНСА ----------
    elif data == "confirm_payment":
        if cb.message.text:
            await cb.message.edit_text(
                "✅ <b>Подтверждение оплаты</b>\n\n"
                "Введите сумму и валюту в формате:\n"
                "<code>1000 RUB</code>\n\n"
                "Примеры:\n"
                "<code>500 RUB</code>\n"
                "<code>10 TON</code>\n"
                "<code>50 USDT</code>\n\n"
                "Доступные валюты: RUB, TON, USDT, Другая валюта",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(text="⬅️ Назад", callback_data="top_up"),
                        ]
                    ]
                )
            )
        else:
            await cb.message.answer(
                "✅ <b>Подтверждение оплаты</b>\n\n"
                "Введите сумму и валюту в формате:\n"
                "<code>1000 RUB</code>\n\n"
                "Примеры:\n"
                "<code>500 RUB</code>\n"
                "<code>10 TON</code>\n"
                "<code>50 USDT</code>\n\n"
                "Доступные валюты: RUB, TON, USDT, Другая валюта",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(text="⬅️ Назад", callback_data="top_up"),
                        ]
                    ]
                )
            )
        
        # Устанавливаем состояние ожидания ввода суммы пополнения
        if user_id not in user_temp_data:
            user_temp_data[user_id] = {}
        user_temp_data[user_id]['waiting_for'] = 'confirm_payment'
        return
    
    # ---------- АДМИН CALLBACKS ----------
    elif data.startswith("admin_"):
        logger.info(f"Admin callback from {user_id}: {data}")
        
        # Проверяем права админа
        if not is_admin(user_id):
            await cb.answer("⛔ Нет доступа", show_alert=True)
            return
        
        # ---------- ГЛАВНОЕ МЕНЮ АДМИНА ----------
        if data == "admin_main":
            try:
                await cb.message.edit_text(
                    "🛠️ <b>Админ панель</b>\n\n"
                    "Выберите действие:",
                    reply_markup=admin_menu()
                )
            except Exception as e:
                await cb.message.answer(
                    "🛠️ <b>Админ панель</b>\n\n"
                    "Выберите действие:",
                    reply_markup=admin_menu()
                )
            return
        
        # ---------- ПРОСМОТР ЛОГОВ ----------
        elif data == "admin_logs_view":
            if not admin_logs:
                try:
                    await cb.message.edit_text(
                        "📜 <b>Логи админских действий</b>\n\n"
                        "Логов пока нет.",
                        reply_markup=InlineKeyboardMarkup(
                            inline_keyboard=[
                                [InlineKeyboardButton(text="⬅️ Назад", callback_data="admin_main")]
                            ]
                        )
                    )
                except:
                    await cb.message.answer(
                        "📜 <b>Логи админских действий</b>\n\n"
                        "Логов пока нет.",
                        reply_markup=InlineKeyboardMarkup(
                            inline_keyboard=[
                                [InlineKeyboardButton(text="⬅️ Назад", callback_data="admin_main")]
                            ]
                        )
                    )
                return
            
            # Показываем последние 10 логов
            recent_logs = admin_logs[-10:]
            
            text = "📜 <b>Последние админские действия</b>\n\n"
            
            for i, log in enumerate(reversed(recent_logs), 1):
                timestamp = log['timestamp']
                admin_id = log['admin_id']
                action = log['action']
                details = log['details']
                
                text += f"{i}. <b>{timestamp}</b>\n"
                text += f"   👤 Админ: {admin_id}\n"
                text += f"   📝 Действие: {action}\n"
                
                if details:
                    details_text = json.dumps(details, ensure_ascii=False, indent=2)
                    if len(details_text) > 100:
                        details_text = details_text[:100] + "..."
                    text += f"   📊 Детали: {details_text}\n"
                
                text += "   ──────────────────\n"
            
            try:
                await cb.message.edit_text(
                    text,
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text="🔄 Обновить", callback_data="admin_logs_view")],
                            [InlineKeyboardButton(text="⬅️ В админку", callback_data="admin_main")]
                        ]
                    )
                )
            except:
                await cb.message.answer(
                    text,
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text="🔄 Обновить", callback_data="admin_logs_view")],
                            [InlineKeyboardButton(text="⬅️ В админку", callback_data="admin_main")]
                        ]
                    )
                )
            return
        
        # ---------- УПРАВЛЕНИЕ СТАТИСТИКОЙ ----------
        elif data == "admin_stats":
            try:
                await cb.message.edit_text(
                    "📊 <b>Управление статистикой пользователя</b>\n\n"
                    "Введите данные в формате:\n"
                    "<code>user_id успешные_сделки рейтинг</code>\n\n"
                    "Примеры:\n"
                    "<code>123456789 15 4.8/5</code>\n"
                    "<code>987654321 3 Нет рейтинга/5</code>\n\n"
                    "Рейтинг должен быть в формате X.X/5",
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text="⬅️ Назад", callback_data="admin_main")]
                        ]
                    )
                )
            except:
                await cb.message.answer(
                    "📊 <b>Управление статистикой пользователя</b>\n\n"
                    "Введите данные в формате:\n"
                    "<code>user_id успешные_сделки рейтинг</code>\n\n"
                    "Примеры:\n"
                    "<code>123456789 15 4.8/5</code>\n"
                    "<code>987654321 3 Нет рейтинга/5</code>\n\n"
                    "Рейтинг должен быть в формате X.X/5",
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text="⬅️ Назад", callback_data="admin_main")]
                        ]
                    )
                )
            # Сохраняем состояние для ожидания ввода
            if user_id not in user_temp_data:
                user_temp_data[user_id] = {}
            user_temp_data[user_id]['waiting_for'] = 'admin_stats'
            return
        
        # ---------- ФЕЙКОВАЯ ОПЛАТА ----------
        elif data == "admin_fake_payment":
            # Показываем список активных сделок для выбора
            active_deals = []
            
            for seller_id, deals in user_deals.items():
                for deal_id, deal_info in deals.items():
                    if deal_info.get('status') == 'Активна':
                        seller_name = deal_info.get('creator_username', f"user_{seller_id}")
                        active_deals.append({
                            'deal_id': deal_id,
                            'seller_id': seller_id,
                            'seller_name': seller_name,
                            'amount': deal_info.get('amount', 0),
                            'currency': deal_info.get('currency', 'RUB'),
                            'description': deal_info.get('description', 'Не указано')
                        })
            
            if not active_deals:
                try:
                    await cb.message.edit_text(
                        "⚠️ <b>Нет активных сделок для оплаты</b>\n\n"
                        "Сначала создайте сделку через обычного пользователя.",
                        reply_markup=InlineKeyboardMarkup(
                            inline_keyboard=[
                                [InlineKeyboardButton(text="⬅️ Назад", callback_data="admin_main")]
                            ]
                        )
                    )
                except:
                    await cb.message.answer(
                        "⚠️ <b>Нет активных сделок для оплаты</b>\n\n"
                        "Сначала создайте сделку через обычного пользователя.",
                        reply_markup=InlineKeyboardMarkup(
                            inline_keyboard=[
                                [InlineKeyboardButton(text="⬅️ Назад", callback_data="admin_main")]
                            ]
                        )
                    )
                return
            
            text = "💳 <b>Выберите сделку для тестовой оплаты:</b>\n\n"
            
            for i, deal in enumerate(active_deals[:10], 1):
                text += (
                    f"{i}. <b>Сделка #{deal['deal_id'][:8]}</b>\n"
                    f"   👤 Продавец: @{deal['seller_name']}\n"
                    f"   💰 Сумма: {deal['amount']} {deal['currency']}\n"
                    f"   📝 Описание: {deal['description'][:30]}...\n"
                    f"   ──────────────────\n"
                )
            
            # Создаем клавиатуру с кнопками для выбора сделки
            keyboard = []
            for i, deal in enumerate(active_deals[:5], 1):
                keyboard.append([
                    InlineKeyboardButton(
                        text=f"💳 #{deal['deal_id'][:8]} - {deal['amount']} {deal['currency']}",
                        callback_data=f"admin_pay_deal_{deal['deal_id']}"
                    )
                ])
            
            keyboard.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="admin_main")])
            
            try:
                await cb.message.edit_text(
                    text,
                    reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard)
                )
            except:
                await cb.message.answer(
                    text,
                    reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard)
                )
            return
        
        # ---------- ВЫБОР СДЕЛКИ ДЛЯ ФЕЙКОВОЙ ОПЛАТЫ ----------
        elif data.startswith("admin_pay_deal_"):
            deal_id = data.replace("admin_pay_deal_", "")
            
            # Находим сделку
            deal_info = None
            seller_id = None
            
            for creator_id, deals in user_deals.items():
                if deal_id in deals:
                    deal_info = deals[deal_id]
                    seller_id = creator_id
                    break
            
            if not deal_info:
                await cb.answer("❌ Сделка не найдена", show_alert=True)
                return
            
            # Создаем фейкового покупателя (админа)
            buyer_id = user_id
            amount = deal_info.get('amount', 0)
            currency = deal_info.get('currency', 'RUB')
            
            # Логируем действие
            log_admin_action(
                admin_id=user_id,
                action="fake_payment",
                details={
                    'deal_id': deal_id,
                    'seller_id': seller_id,
                    'seller_username': deal_info.get('creator_username', 'Неизвестно'),
                    'amount': amount,
                    'currency': currency,
                    'description': deal_info.get('description', 'Не указано')
                }
            )
            
            # Обновляем статус сделки
            deal_info['status'] = 'оплачена'
            deal_info['buyer_id'] = buyer_id
            deal_info['buyer_username'] = cb.from_user.username or f"user_{buyer_id}"
            deal_info['buyer_first_name'] = cb.from_user.first_name or "Покупатель"
            deal_info['payment_time'] = datetime.now().strftime("%d.%m.%Y %H:%M")
            user_deals[seller_id][deal_id] = deal_info
            
            # ОБНОВЛЯЕМ ВСЕ СООБЩЕНИЯ О СДЕЛКЕ
            await update_deal_message(deal_id, deal_info)
            
            # Сохраняем информацию об оплате
            payment_id = f"fake_pay_{deal_id}_{buyer_id}"
            user_payments[payment_id] = {
                'deal_id': deal_id,
                'buyer_id': buyer_id,
                'seller_id': seller_id,
                'amount': amount,
                'currency': currency,
                'description': deal_info.get('description', 'Не указано'),
                'payment_time': datetime.now().strftime("%d.%m.%Y %H:%M"),
                'status': 'pending'
            }
            
            pending_shipments[deal_id] = {
                'buyer_id': buyer_id,
                'buyer_username': cb.from_user.username or f"user_{buyer_id}",
                'seller_id': seller_id,
                'amount': amount,
                'currency': currency,
                'description': deal_info.get('description', 'Не указано'),
                'payment_time': datetime.now().strftime("%d.%m.%Y %H:%M")
            }
            
            # ОТПРАВЛЯЕМ УВЕДОМЛЕНИЯ ПРОДАВЦУ
            buyer_info = {
                'id': buyer_id,
                'username': cb.from_user.username,
                'first_name': cb.from_user.first_name or "Покупатель"
            }
            await notify_seller_about_payment(deal_id, deal_info, buyer_info, is_fake=True)
            
            try:
                await cb.message.edit_text(
                    f"✅ <b>Тестовая оплата успешно выполнена!</b>\n\n"
                    f"📋 <b>Сделка #{deal_id}</b>\n"
                    f"👤 <b>Продавец:</b> @{deal_info.get('creator_username', 'Пользователь')}\n"
                    f"💰 <b>Сумма:</b> {amount} {currency}\n"
                    f"📝 <b>Описание:</b> {deal_info.get('description', 'Не указано')}\n\n"
                    f"🛠️ <b>Продавец получил уведомление об оплате.</b>\n"
                    f"Теперь он может подтвердить отправку товара.\n\n"
                    f"📝 <b>Действие записано в логи.</b>",
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text="🔄 Еще оплата", callback_data="admin_fake_payment")],
                            [InlineKeyboardButton(text="📜 Логи", callback_data="admin_logs_view")],
                            [InlineKeyboardButton(text="⬅️ В админку", callback_data="admin_main")]
                        ]
                    )
                )
            except:
                await cb.message.answer(
                    f"✅ <b>Тестовая оплата успешно выполнена!</b>\n\n"
                    f"📋 <b>Сделка #{deal_id}</b>\n"
                    f"👤 <b>Продавец:</b> @{deal_info.get('creator_username', 'Пользователь')}\n"
                    f"💰 <b>Сумма:</b> {amount} {currency}\n"
                    f"📝 <b>Описание:</b> {deal_info.get('description', 'Не указано')}\n\n"
                    f"🛠️ <b>Продавец получил уведомление об оплате.</b>\n"
                    f"Теперь он может подтвердить отправку товара.\n\n"
                    f"📝 <b>Действие записано в логи.</b>",
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text="🔄 Еще оплата", callback_data="admin_fake_payment")],
                            [InlineKeyboardButton(text="📜 Логи", callback_data="admin_logs_view")],
                            [InlineKeyboardButton(text="⬅️ В админку", callback_data="admin_main")]
                        ]
                    )
                )
            return
        
        # ---------- ПРОСМОТР ПОЛЬЗОВАТЕЛЕЙ ----------
        elif data == "admin_users":
            # Показываем последних 10 пользователей с балансом
            recent_users = list(user_balances.keys())[-10:]
            
            text = "👥 <b>Последние пользователи</b>\n\n"
            
            for i, uid in enumerate(recent_users, 1):
                username = "Неизвестно"
                
                rub_balance = get_user_balance(uid, "RUB")
                ton_balance = get_user_balance(uid, "TON")
                usdt_balance = get_user_balance(uid, "USDT")
                success_deals = user_success_deals.get(uid, 0)
                rating = user_ratings.get(uid, "Нет рейтинга/5")
                
                text += (
                    f"{i}. <b>ID:</b> {uid}\n"
                    f"   👤 <b>Username:</b> {username}\n"
                    f"   💰 <b>Баланс:</b> RUB: {rub_balance}, TON: {ton_balance}, USDT: {usdt_balance}\n"
                    f"   📊 <b>Сделки:</b> {success_deals}\n"
                    f"   ⭐ <b>Рейтинг:</b> {rating}\n"
                    f"   ──────────────────\n"
                )
            
            try:
                await cb.message.edit_text(
                    text,
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text="⬅️ Назад", callback_data="admin_main")]
                        ]
                    )
                )
            except:
                await cb.message.answer(
                    text,
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text="⬅️ Назад", callback_data="admin_main")]
                        ]
                    )
                )
            return
        
        # ---------- СТАТИСТИКА СИСТЕМЫ ----------
        elif data == "admin_system_stats":
            total_users = len(user_balances)
            total_deals = sum(len(deals) for deals in user_deals.values())
            total_success_deals = sum(user_success_deals.values())
            total_pending = len(pending_shipments)
            
            total_rub = sum(bal.get("RUB", 0) for bal in user_balances.values())
            total_ton = sum(bal.get("TON", 0) for bal in user_balances.values())
            total_usdt = sum(bal.get("USDT", 0) for bal in user_balances.values())
            
            text = (
                "📈 <b>Статистика системы</b>\n\n"
                f"👥 <b>Всего пользователей:</b> {total_users}\n"
                f"📋 <b>Всего сделок:</b> {total_deals}\n"
                f"✅ <b>Успешных сделок:</b> {total_success_deals}\n"
                f"⏳ <b>Ожидают отправки:</b> {total_pending}\n\n"
                f"💰 <b>Общий баланс системы:</b>\n"
                f"• RUB: {total_rub:.2f}\n"
                f"• TON: {total_ton:.2f}\n"
                f"• USDT: {total_usdt:.2f}\n\n"
                f"🛠️ <b>Админы:</b> {len(admin_users)}\n"
                f"📜 <b>Админских действий:</b> {len(admin_logs)}\n"
                f"🕒 <b>Время работы:</b> {datetime.now().strftime('%H:%M %d.%m.%Y')}"
            )
            
            try:
                await cb.message.edit_text(
                    text,
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text="🔄 Обновить", callback_data="admin_system_stats")],
                            [InlineKeyboardButton(text="📜 Логи", callback_data="admin_logs_view")],
                            [InlineKeyboardButton(text="⬅️ Назад", callback_data="admin_main")]
                        ]
                    )
                )
            except:
                await cb.message.answer(
                    text,
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text="🔄 Обновить", callback_data="admin_system_stats")],
                            [InlineKeyboardButton(text="📜 Логи", callback_data="admin_logs_view")],
                            [InlineKeyboardButton(text="⬅️ Назад", callback_data="admin_main")]
                        ]
                    )
                )
            return
    
    # ---------- ПРОЧИЕ КНОПКИ ----------
    elif data in ["active_deals", "completed_deals", "disputed_deals", "deal_settings", "my_active_deals"]:
        await cb.answer("Раздел в разработке", show_alert=True)
        return
    
    elif data.startswith("edit_deal_") or data.startswith("cancel_deal_"):
        await cb.answer("Функция в разработке", show_alert=True)
        return
    
    # ---------- НЕИЗВЕСТНАЯ КОМАНДА ----------
    else:
        logger.warning(f"Unknown callback: {data}")
        await cb.answer("Неизвестная команда", show_alert=True)

# ---------- ОБРАБОТКА ТЕКСТОВЫХ СООБЩЕНИЙ ----------
@dp.message()
async def handle_text(message: Message):
    user_id = message.from_user.id
    text = message.text.strip() if message.text else ""
    lang = get_user_lang(user_id)
    
    # Пропускаем команды
    if not text or text.startswith('/'):
        return
    
    logger.info(f"Text from {user_id}: {text[:50]}...")
    
    # ---------- ПОДТВЕРЖДЕНИЕ ОПЛАТЫ ДЛЯ ПОПОЛНЕНИЯ БАЛАНСА ----------
    if user_id in user_temp_data and user_temp_data[user_id].get('waiting_for') == 'confirm_payment':
        # Обрабатываем ввод суммы пополнения
        parts = text.split()
        
        if len(parts) != 2:
            await message.answer(
                "❌ Неверный формат. Нужно: сумма валюта\n"
                "Пример: <code>1000 RUB</code>",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="⬅️ Назад", callback_data="top_up")]
                    ]
                )
            )
            return
        
        try:
            amount = float(parts[0])
            currency = parts[1].upper()
        except ValueError:
            await message.answer(
                "❌ Неверный формат. Сумма должна быть числом.\n"
                "Пример: <code>1000 RUB</code>",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="⬅️ Назад", callback_data="top_up")]
                    ]
                )
            )
            return
        
        # Проверяем валюту
        valid_currencies = ["RUB", "TON", "USDT", "Другая валюта"]
        if currency not in valid_currencies:
            await message.answer(
                f"❌ Неверная валюта. Доступные: {', '.join(valid_currencies)}",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="⬅️ Назад", callback_data="top_up")]
                    ]
                )
            )
            return
        
        # Пополняем баланс
        old_balance = get_user_balance(user_id, currency)
        update_user_balance(user_id, amount, currency)
        new_balance = get_user_balance(user_id, currency)
        
        await message.answer(
            f"✅ <b>Баланс пополнен на {amount} {currency}!</b>\n\n"
            f"💰 <b>Старый баланс:</b> {old_balance} {currency}\n"
            f"➕ <b>Пополнено:</b> {amount} {currency}\n"
            f"💰 <b>Новый баланс:</b> {new_balance} {currency}\n\n"
            f"Теперь вы можете оплачивать сделки с вашего баланса!",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="💳 Еще пополнить", callback_data="top_up")],
                    [InlineKeyboardButton(text="📝 Создать сделку", callback_data="create_deal")],
                    [InlineKeyboardButton(text="⬅️ Главное меню", callback_data="back_to_main")]
                ]
            )
        )
        
        # Очищаем состояние
        del user_temp_data[user_id]['waiting_for']
        return
    
    # ---------- ОБРАБОТКА АДМИНСКИХ КОМАНД ----------
    if is_admin(user_id) and user_id in user_temp_data and user_temp_data[user_id].get('waiting_for'):
        action = user_temp_data[user_id]['waiting_for']
        
        # ---------- УПРАВЛЕНИЕ СТАТИСТИКОЙ ----------
        if action == 'admin_stats':
            parts = text.split()
            
            if len(parts) < 3:
                await message.answer(
                    "❌ Неверный формат. Нужно: user_id успешные_сделки рейтинг\n"
                    "Пример: <code>123456789 15 4.8/5</code>",
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text="⬅️ Отмена", callback_data="admin_main")]
                        ]
                    )
                )
                return
            
            try:
                target_user_id = int(parts[0])
                success_deals = int(parts[1])
            except ValueError:
                await message.answer(
                    "❌ Неверный формат. ID и количество сделок должны быть числами.",
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text="⬅️ Отмена", callback_data="admin_main")]
                        ]
                    )
                )
                return
            
            rating = ' '.join(parts[2:])
            
            # Проверяем формат рейтинга
            if "/5" not in rating and rating != "Нет рейтинга/5":
                rating = f"{rating}/5"
            
            # Обновляем статистику
            old_success_deals = user_success_deals.get(target_user_id, 0)
            old_rating = user_ratings.get(target_user_id, "Нет рейтинга/5")
            
            user_success_deals[target_user_id] = success_deals
            user_ratings[target_user_id] = rating
            
            # Логируем действие
            log_admin_action(
                admin_id=user_id,
                action="stats_update",
                details={
                    'target_user_id': target_user_id,
                    'old_success_deals': old_success_deals,
                    'new_success_deals': success_deals,
                    'old_rating': old_rating,
                    'new_rating': rating
                }
            )
            
            # Отправляем результат
            await message.answer(
                f"✅ <b>Статистика обновлена!</b>\n\n"
                f"👤 <b>Пользователь ID:</b> {target_user_id}\n"
                f"📊 <b>Успешные сделки:</b> {old_success_deals} → {success_deals}\n"
                f"⭐ <b>Рейтинг:</b> {old_rating} → {rating}\n\n"
                f"<i>Статистика успешно обновлена</i>\n"
                f"📝 <b>Действие записано в логи.</b>",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="🔄 Еще операция", callback_data="admin_stats")],
                        [InlineKeyboardButton(text="📜 Логи", callback_data="admin_logs_view")],
                        [InlineKeyboardButton(text="⬅️ В админку", callback_data="admin_main")]
                    ]
                )
            )
            
            # Очищаем состояние
            del user_temp_data[user_id]['waiting_for']
            return
    
    # ---------- СОЗДАНИЕ СДЕЛКИ ----------
    if user_id in user_temp_data and 'deal_data' in user_temp_data[user_id]:
        deal_data = user_temp_data[user_id]['deal_data']
        
        # Если есть валюта, но нет суммы
        if deal_data.get('currency') and deal_data.get('amount') == 0:
            try:
                amount = float(text)
                
                min_amounts = {
                    'RUB': 10,
                    'TON': 0.01,
                    'USDT': 0.01,
                    'Другая валюта': 0.01
                }
                
                min_amount = min_amounts.get(deal_data['currency'], 0.01)
                
                if amount < min_amount:
                    await message.answer(
                        f"❌ Слишком маленькая сумма!\n"
                        f"Минимальная сумма: {min_amount} {deal_data['currency']}\n\n"
                        f"Пожалуйста, введите сумму больше {min_amount}:",
                        reply_markup=InlineKeyboardMarkup(
                            inline_keyboard=[
                                [
                                    InlineKeyboardButton(text="⬅️ Отмена", callback_data="create_deal"),
                                ]
                            ]
                        )
                    )
                    return
                
                deal_data['amount'] = amount
                
                await message.answer(
                    f"✅ Сумма: <b>{amount} {deal_data['currency']}</b>\n\n"
                    "Теперь введите описание сделки:\n"
                    "Пример: <code>Продажа аккаунта Steam</code>\n"
                    "Или: <code>Покупка игровой валюты</code>\n\n"
                    "<i>Опишите подробно, что продаете/покупаете</i>",
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [
                                InlineKeyboardButton(text="⬅️ Отмена", callback_data="create_deal"),
                            ]
                        ]
                    )
                )
                return
                
            except ValueError:
                await message.answer(
                    "❌ Неверный формат суммы.\n"
                    "Введите число, например: <code>1000</code> или <code>0.5</code>",
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [
                                InlineKeyboardButton(text="⬅️ Отмена", callback_data="create_deal"),
                            ]
                        ]
                    )
                )
                return
        
        # Если есть сумма, но нет описания
        elif deal_data.get('amount') > 0 and not deal_data.get('description'):
            if len(text) < 3:
                await message.answer(
                    "❌ Слишком короткое описание.\n"
                    "Пожалуйста, опишите сделку подробнее (минимум 3 символа):",
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [
                                InlineKeyboardButton(text="⬅️ Отмена", callback_data="create_deal"),
                            ]
                        ]
                    )
                )
                return
            
            deal_data['description'] = text
            
            # Генерируем ID сделки
            deal_id = generate_deal_id()
            
            # Сохраняем сделку
            if user_id not in user_deals:
                user_deals[user_id] = {}
            
            user_deals[user_id][deal_id] = deal_data.copy()
            logger.info(f"Deal {deal_id} created by user {user_id}")
            
            # Логирование создания сделки
            if is_admin(user_id):
                log_admin_action(
                    admin_id=user_id,
                    action="deal_created",
                    details={
                        'deal_id': deal_id,
                        'deal_type': deal_data.get('type', 'Неизвестно'),
                        'currency': deal_data.get('currency', 'Неизвестно'),
                        'amount': deal_data.get('amount', 0),
                        'description': deal_data.get('description', 'Не указано'),
                        'creator_id': user_id,
                        'creator_username': message.from_user.username or f"user_{user_id}"
                    }
                )
            
            # Создаем ссылку на сделку
            deal_link = f"https://t.me/{BOT_USERNAME}?start=deal_{deal_id}"
            
            # Отправляем подтверждение
            success_text = (
                f"✅ <b>Сделка создана!</b>\n\n"
                f"📝 <b>ID сделки:</b> {deal_id}\n"
                f"💰 <b>Тип:</b> {deal_data['type']}\n"
                f"💎 <b>Валюта:</b> {deal_data['currency']}\n"
                f"🔢 <b>Сумма:</b> {deal_data['amount']}\n"
                f"📋 <b>Описание:</b> {deal_data['description']}\n"
                f"⏰ <b>Создана:</b> {deal_data['created_at']}\n"
                f"📅 <b>Активна до:</b> {deal_data['expires_at']}\n\n"
                f"🔗 <b>Ссылка на сделку:</b>\n"
                f"<code>{deal_link}</code>\n\n"
                f"<i>Поделитесь этой ссылкой с покупателем/продавцом</i>"
            )
            
            try:
                photo = FSInputFile("banner.png")
                await message.answer_photo(
                    photo=photo,
                    caption=success_text,
                    reply_markup=confirm_deal_keyboard(deal_id, lang),
                )
            except FileNotFoundError:
                await message.answer(
                    success_text,
                    reply_markup=confirm_deal_keyboard(deal_id, lang),
                )
            
            # Очищаем временные данные
            del user_temp_data[user_id]
            return
    
    # ---------- СОХРАНЕНИЕ РЕКВИЗИТОВ ----------
    elif user_id in user_temp_data and 'current_currency' in user_temp_data[user_id]:
        currency = user_temp_data[user_id]['current_currency']
        
        if not text or len(text) < 5:
            await message.answer(
                "❌ Слишком короткие реквизиты. Минимум 5 символов:",
                reply_markup=back_to_requisites_keyboard(lang)
            )
            return
        
        # Сохраняем реквизиты
        if user_id not in user_requisites:
            user_requisites[user_id] = []
        
        # Удаляем старые реквизиты для этой валюты
        user_requisites[user_id] = [
            req for req in user_requisites[user_id] 
            if req.get('currency') != currency
        ]
        
        # Добавляем новые реквизиты
        current_date = datetime.now().strftime("%d.%m.%Y %H:%M")
        user_requisites[user_id].append({
            'currency': currency,
            'text': text,
            'date': current_date
        })
        
        logger.info(f"Requisites saved for user {user_id}, currency: {currency}")
        
        # Получаем список всех реквизитов пользователя
        requisites_list = get_user_requisites_text(user_id)
        
        await message.answer(
            f"✅ Реквизиты для {currency} сохранены!\n\n"
            f"<b>Ваши реквизиты:</b>\n<code>{text}</code>\n\n"
            f"📅 Дата добавления: {current_date}\n\n"
            f"{requisites_list}",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(text="📝 Создать сделку", callback_data="create_deal"),
                        InlineKeyboardButton(text="📥 Еще реквизиты", callback_data="requisites"),
                    ],
                    [
                        InlineKeyboardButton(text="⬅️ Главное меню", callback_data="back_to_main"),
                    ]
                ]
            )
        )
        
        # Очищаем временные данные
        del user_temp_data[user_id]['current_currency']
        if not user_temp_data[user_id]:
            del user_temp_data[user_id]
        return

# ---------- КОМАНДА /PENDING ----------
@dp.message(Command("pending"))
async def show_pending_shipments_cmd(message: Message):
    user_id = message.from_user.id
    
    # Проверяем, есть ли сделки, ожидающие отправки
    pending_count = 0
    
    if user_id in user_deals:
        for deal_id, deal_info in user_deals[user_id].items():
            if deal_info.get('status') == 'оплачена':
                pending_count += 1
    
    if pending_count > 0:
        await message.answer(
            f"📦 У вас {pending_count} сделок, ожидающих отправки товара.",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="📋 Просмотреть",
                            callback_data="shipment_menu"
                        )
                    ]
                ]
            )
        )
    else:
        await message.answer("У вас нет сделок, ожидающих отправки товара.")

# ---------- ЗАПУСК БОТА ----------
async def main():
    print("=" * 60)
    print("🤖 Playerok Gifts Bot запущен")
    print(f"🔗 Бот: @{BOT_USERNAME}")
    print(f"📞 Поддержка: {SUPPORT_USERNAME}")
    print(f"👨‍💼 Менеджер: {MANAGER_USERNAME}")
    print(f"🛠️ Админы: {len(admin_users)} пользователей")
    print("=" * 60)
    print("✅ Доступные функции:")
    print("   1. 📝 Создание сделок")
    print("   2. 💳 Оплата сделок с баланса")
    print("   3. 💰 Управление реквизитами")
    print("   4. 📊 Статистика и рейтинги")
    print("   5. 👥 Реферальная система")
    print("   6. 💳 Пополнение баланса (/topup)")
    print("   7. 🛠️ Админ-панель (/killedteam)")
    print("   8. 📦 Управление отправками (/pending)")
    print("=" * 60)
    print("⌛ Ожидание сообщений...")

    # Инициализация данных из файла статистики
    try:
        if os.path.exists(STATS_DATA):
            with open(STATS_DATA, 'r', encoding='utf-8') as f:
                data = json.load(f)
                user_balances.update(data.get('balances', {}))
                user_success_deals.update(data.get('success_deals', {}))
                user_ratings.update(data.get('ratings', {}))
                logger.info("Статистика загружена из файла")
    except Exception as e:
        logger.error(f"Ошибка загрузки статистики: {e}")

    # Запуск бота
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Ошибка запуска бота: {e}")
    finally:
        # Сохранение данных при завершении
        try:
            data_to_save = {
                'balances': user_balances,
                'success_deals': user_success_deals,
                'ratings': user_ratings
            }
            with open(STATS_DATA, 'w', encoding='utf-8') as f:
                json.dump(data_to_save, f, ensure_ascii=False, indent=2)
            logger.info("Статистика сохранена в файл")
        except Exception as e:
            logger.error(f"Ошибка сохранения статистики: {e}")

        await bot.session.close()
        print("\n🛑 Бот остановлен")

if __name__ == "__main__":
    # Запускаем бота
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n🛑 Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        print(f"\n❌ Критическая ошибка: {e}")