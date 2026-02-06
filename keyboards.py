# keyboards.py - ИСПРАВЛЕННАЯ ВЕРСИЯ
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# ---------- ГЛАВНОЕ МЕНЮ ----------
def main_menu(lang: str = "ru") -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(text="📝 Создать сделку", callback_data="create_deal"),
            InlineKeyboardButton(text="📊 Мои сделки", callback_data="my_deals"),
        ],
        [
            InlineKeyboardButton(text="💰 Реквизиты", callback_data="requisites"),
            InlineKeyboardButton(text="📈 Статистика", callback_data="stats"),
        ],
        [
            InlineKeyboardButton(text="👥 Реферальная", callback_data="referral"),
            InlineKeyboardButton(text="🌍 Язык", callback_data="language"),
        ]
    ]
    
    if lang == "en":
        keyboard = [
            [
                InlineKeyboardButton(text="📝 Create deal", callback_data="create_deal"),
                InlineKeyboardButton(text="📊 My deals", callback_data="my_deals"),
            ],
            [
                InlineKeyboardButton(text="💰 Requisites", callback_data="requisites"),
                InlineKeyboardButton(text="📈 Statistics", callback_data="stats"),
            ],
            [
                InlineKeyboardButton(text="👥 Referral", callback_data="referral"),
                InlineKeyboardButton(text="🌍 Language", callback_data="language"),
            ]
        ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def language_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en"),
            ],
            [
                InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_main"),
            ]
        ]
    )

# ---------- РЕКВИЗИТЫ ----------
def requisites_menu(lang: str = "ru") -> InlineKeyboardMarkup:
    if lang == "en":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="💎 Add TON", callback_data="req_ton"),
                    InlineKeyboardButton(text="💵 Add USDT", callback_data="req_usdt"),
                ],
                [
                    InlineKeyboardButton(text="💰 Add RUB", callback_data="req_rub"),
                    InlineKeyboardButton(text="💎 Other currency", callback_data="req_any"),
                ],
                [
                    InlineKeyboardButton(text="💰 Check balance", callback_data="check_balance"),
                    InlineKeyboardButton(text="💳 Top up balance", callback_data="top_up"),
                ],
                [
                    InlineKeyboardButton(text="⬅️ Back", callback_data="back_to_main"),
                ]
            ]
        )
    
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="💎 Добавить TON", callback_data="req_ton"),
                InlineKeyboardButton(text="💵 Добавить USDT", callback_data="req_usdt"),
            ],
            [
                InlineKeyboardButton(text="💰 Добавить RUB", callback_data="req_rub"),
                InlineKeyboardButton(text="💎 Другая валюта", callback_data="req_any"),
            ],
            [
                InlineKeyboardButton(text="💰 Проверить баланс", callback_data="check_balance"),
                InlineKeyboardButton(text="💳 Пополнить баланс", callback_data="top_up"),
            ],
            [
                InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_main"),
            ]
        ]
    )

def back_to_requisites_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    if lang == "en":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="⬅️ Back", callback_data="requisites"),
                ]
            ]
        )
    
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⬅️ Назад", callback_data="requisites"),
            ]
        ]
    )

# ---------- СОЗДАНИЕ СДЕЛКИ ----------
def deal_menu(lang: str = "ru") -> InlineKeyboardMarkup:
    if lang == "en":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="💎 Sell", callback_data="deal_sell"),
                    InlineKeyboardButton(text="💰 Buy", callback_data="deal_buy"),
                ],
                [
                    InlineKeyboardButton(text="⬅️ Back", callback_data="back_to_main"),
                ]
            ]
        )
    
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="💎 Продать", callback_data="deal_sell"),
                InlineKeyboardButton(text="💰 Купить", callback_data="deal_buy"),
            ],
            [
                InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_main"),
            ]
        ]
    )

def deal_type_menu(lang: str = "ru") -> InlineKeyboardMarkup:
    if lang == "en":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="💎 TON", callback_data="deal_ton"),
                    InlineKeyboardButton(text="💵 USDT", callback_data="deal_usdt"),
                ],
                [
                    InlineKeyboardButton(text="💰 RUB", callback_data="deal_rub"),
                    InlineKeyboardButton(text="💎 Other", callback_data="deal_other"),
                ],
                [
                    InlineKeyboardButton(text="⬅️ Back", callback_data="create_deal"),
                ]
            ]
        )
    
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="💎 TON", callback_data="deal_ton"),
                InlineKeyboardButton(text="💵 USDT", callback_data="deal_usdt"),
            ],
            [
                InlineKeyboardButton(text="💰 RUB", callback_data="deal_rub"),
                InlineKeyboardButton(text="💎 Другая", callback_data="deal_other"),
            ],
            [
                InlineKeyboardButton(text="⬅️ Назад", callback_data="create_deal"),
            ]
        ]
    )

def confirm_deal_keyboard(deal_id: str, lang: str = "ru") -> InlineKeyboardMarkup:
    if lang == "en":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔗 Share link", 
                        url=f"https://t.me/share/url?url=https://t.me/BOT_USERNAME?start%3Ddeal_{deal_id}"
                    )
                ],
                [
                    InlineKeyboardButton(text="📊 My deals", callback_data="my_deals"),
                    InlineKeyboardButton(text="➕ New deal", callback_data="create_deal"),
                ],
                [
                    InlineKeyboardButton(text="⬅️ Main menu", callback_data="back_to_main"),
                ]
            ]
        )
    
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔗 Поделиться ссылкой", 
                    url=f"https://t.me/share/url?url=https://t.me/BOT_USERNAME?start%3Ddeal_{deal_id}"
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

# ---------- МОИ СДЕЛКИ ----------
def my_deals_menu(active_deals=None, pending_deals=False, lang: str = "ru"):
    keyboard = []
    
    if active_deals:
        for i, (deal_id, deal_info) in enumerate(active_deals[:3], 1):
            keyboard.append([
                InlineKeyboardButton(
                    text=f"📋 Сделка #{deal_id[:8]}",
                    callback_data=f"view_my_deal_{deal_id}"
                )
            ])
    
    if pending_deals:
        keyboard.append([
            InlineKeyboardButton(text="📦 Ожидают отправки", callback_data="shipment_menu")
        ])
    
    if lang == "en":
        keyboard.append([
            InlineKeyboardButton(text="➕ New deal", callback_data="create_deal")
        ])
        keyboard.append([
            InlineKeyboardButton(text="⬅️ Back", callback_data="back_to_main")
        ])
    else:
        keyboard.append([
            InlineKeyboardButton(text="➕ Новая сделка", callback_data="create_deal")
        ])
        keyboard.append([
            InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_main")
        ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def deal_payment_keyboard(deal_id: str, amount: float, currency: str, has_balance: bool, lang: str = "ru"):
    if lang == "en":
        if has_balance:
            return InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text=f"✅ Pay {amount} {currency} from balance",
                            callback_data=f"pay_deal_{deal_id}"
                        )
                    ],
                    [
                        InlineKeyboardButton(text="📞 Support", url="https://t.me/SUPPORT_USERNAME"),
                    ],
                    [
                        InlineKeyboardButton(text="⬅️ Back", callback_data="back_to_main"),
                    ]
                ]
            )
        else:
            return InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text=f"💳 Top up balance",
                            callback_data="top_up"
                        )
                    ],
                    [
                        InlineKeyboardButton(text="📞 Support", url="https://t.me/SUPPORT_USERNAME"),
                    ],
                    [
                        InlineKeyboardButton(text="⬅️ Back", callback_data="back_to_main"),
                    ]
                ]
            )
    
    if has_balance:
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text=f"✅ Оплатить {amount} {currency} с баланса",
                        callback_data=f"pay_deal_{deal_id}"
                    )
                ],
                [
                    InlineKeyboardButton(text="📞 Поддержка", url="https://t.me/SUPPORT_USERNAME"),
                ],
                [
                    InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_main"),
                ]
            ]
        )
    else:
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text=f"💳 Пополнить баланс",
                        callback_data="top_up"
                    )
                ],
                [
                    InlineKeyboardButton(text="📞 Поддержка", url="https://t.me/SUPPORT_USERNAME"),
                ],
                [
                    InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_main"),
                ]
            ]
        )

# ---------- СТАТИСТИКА ----------
def stats_keyboard(lang: str = "ru"):
    if lang == "en":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="📊 User stats", callback_data="my_ref_stats"),
                ],
                [
                    InlineKeyboardButton(text="⬅️ Back", callback_data="back_to_main"),
                ]
            ]
        )
    
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📊 Статистика", callback_data="my_ref_stats"),
            ],
            [
                InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_main"),
            ]
        ]
    )

# ---------- РЕФЕРАЛЬНАЯ СИСТЕМА ----------
def referral_menu(lang: str = "ru"):
    if lang == "en":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="📊 My stats", callback_data="my_ref_stats"),
                ],
                [
                    InlineKeyboardButton(text="📤 Share", callback_data="share_ref"),
                ],
                [
                    InlineKeyboardButton(text="⬅️ Back", callback_data="back_to_main"),
                ]
            ]
        )
    
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📊 Моя статистика", callback_data="my_ref_stats"),
            ],
            [
                InlineKeyboardButton(text="📤 Поделиться", callback_data="share_ref"),
            ],
            [
                InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_main"),
            ]
        ]
    )

def referral_stats_keyboard(lang: str = "ru"):
    if lang == "en":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="📤 Share", callback_data="share_ref"),
                ],
                [
                    InlineKeyboardButton(text="⬅️ Back", callback_data="referral"),
                ]
            ]
        )
    
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📤 Поделиться", callback_data="share_ref"),
            ],
            [
                InlineKeyboardButton(text="⬅️ Назад", callback_data="referral"),
            ]
        ]
    )

def share_ref_keyboard(lang: str = "ru"):
    if lang == "en":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="⬅️ Back", callback_data="referral"),
                ]
            ]
        )
    
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⬅️ Назад", callback_data="referral"),
            ]
        ]
    )

# ---------- АДМИН ПАНЕЛЬ ----------
def admin_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📊 Управление статистикой", callback_data="admin_stats"),
            ],
            [
                InlineKeyboardButton(text="💳 Тестовая оплата", callback_data="admin_fake_payment"),
            ],
            [
                InlineKeyboardButton(text="👥 Пользователи", callback_data="admin_users"),
            ],
            [
                InlineKeyboardButton(text="📈 Статистика системы", callback_data="admin_system_stats"),
            ],
            [
                InlineKeyboardButton(text="📜 Логи действий", callback_data="admin_logs_view"),
            ],
            [
                InlineKeyboardButton(text="⬅️ Главное меню", callback_data="back_to_main"),
            ]
        ]
    )