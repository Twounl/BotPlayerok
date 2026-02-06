# Тексты на русском языке
TEXTS_RU = {
    "start": (
        "<b>Добро пожаловать в Playerok Gifts</b>️\n\n"
        "Безопасные сделки с гарантией\n\n"
        "🛡 <b>Защита от мошенников</b>\n"
        "💳 <b>Автоматическое удержание средств</b>\n"
        "📊 <b>Прозрачная статистика</b>\n"
        "📞 <b>Поддержка 24/7</b>\n"
        "📜 <b>История сделок</b>\n\n"
        "Выберите раздел ниже:"
    ),
    
    "stats": (
        "📊 <b>Статистика Playerok Gifts</b>\n\n"
        "🤝 <b>Всего сделок:</b> 3127\n"
        "✅ <b>Успешных сделок:</b> 3041\n"
        "💰 <b>Общий объем:</b> $27850\n"
        "⭐️ <b>Средний рейтинг:</b> 4.8/5.0\n"
        "🟢 <b>Онлайн сейчас:</b> 847\n\n"
        "📈 <b>Наши преимущества:</b>\n"
        "• 🔒 Гарант-сервис на все сделки\n"
        "• ⚡️ Мгновенная доставка товаров\n"
        "• 🛡️ Защита от мошенников\n"
        "• 💎 Проверенные продавцы\n"
        "• 📞 24/7 Поддержка\n"
        "• ⭐️ 97.2% положительных отзывов\n\n"
        "📞 <b>Поддержка:</b> @ManagerPlayrock\n\n"
        "<i>Статистика обновляется каждые 5 минут</i>"
    ),
    
    "my_deals_empty": (
        "📊 <b>Ваши сделки</b>\n\n"
        "🟡 <b>Активные сделки:</b> 0\n\n"
        "У вас еще нет активных сделок.\n"
        "Создайте первую сделку!"
    ),
    
    "referral_stats": (
        "🎁 <b>Реферальная система</b>\n\n"
        "👥 <b>Ваши рефералы:</b> 0\n"
        "🔗 <b>Ваша реферальная ссылка:</b>\n"
        "https://t.me/PlayrockchanelRobot?start=ref_{ref_code}\n\n"
        "💎 <b>За каждого приглашённого друга вы получаете бонусы!</b>"
    ),
    
    "personal_ref_stats": (
        "📊 <b>Ваша реферальная статистика:</b>\n\n"
        "👥 <b>Количество рефералов:</b> 0\n"
        "💰 <b>Заработано бонусов:</b> 0 ₽\n"
        "👤 <b>Активные рефералы:</b> 0\n"
        "📅 <b>Приглашено за месяц:</b> 0"
    ),
    
    "share_text": (
        "📤 <b>Текст для分享:</b>\n\n"
        "Присоединяйся к Playerok Gifts! 🔥\n"
        "Безопасные P2P-сделки с гарантом\n\n"
        "https://t.me/PlayrockchanelRobot?start=ref_{ref_code}\n\n"
        "<i>Поделитесь этим текстом с друзьями</i>"
    ),
    
    "deal_info": (
        "💳 <b>Информация о сделке #{deal_id}</b>\n\n"
        "👤 <b>Вы покупатель в сделке.</b>\n"
        "📌 <b>Продавец:</b> @{seller_username} ({seller_id})\n"
        "📊 <b>Успешных сделок у продавца:</b> {seller_success_deals}\n"
        "⭐ <b>Рейтинг продавца:</b> {seller_rating}\n\n"
        "• <b>Вы покупаете:</b> {description}\n\n"
        "🏦 <b>Адрес для оплаты:</b>\n"
        "{requisite}\n\n"
        "💰 <b>Сумма к оплате:</b> {amount} {currency}\n"
        "📝 <b>Комментарий к платежу(мемо):</b> {payment_comment}\n\n"
        "⚠️ <b>Пожалуйста, убедитесь в правильности данных перед оплатой. Комментарий(мемо) обязателен!</b>\n\n"
        "В случае если вы отправили транзакцию без комментария заполните форму — {support_username}"
    ),
    
    "balance_info": "🔴 <b>ВНИМАНИЕ!</b>\nНа вашем балансе недостаточно средств.\nВаш баланс: {balance} {currency}\nТребуется: {amount} {currency}\nНедостает: {missing} {currency}",
    
    "balance_ok": "🟢 <b>Баланс проверен</b>\nНа вашем балансе достаточно средств: {balance} {currency}",
    
    "no_requisites": "⚠️ <b>Для создания сделки нужны реквизиты!</b>\n\nПожалуйста, сначала добавьте хотя бы один способ получения средств.",
    
    "deal_created": (
        "✅ <b>Сделка создана!</b>\n\n"
        "📝 <b>ID сделки:</b> {deal_id}\n"
        "💰 <b>Тип:</b> {deal_type}\n"
        "💎 <b>Валюта:</b> {currency}\n"
        "🔢 <b>Сумма:</b> {amount}\n"
        "📋 <b>Описание:</b> {description}\n"
        "⏰ <b>Создана:</b> {created_at}\n"
        "📅 <b>Активна до:</b> {expires_at}\n\n"
        "🔗 <b>Ссылка на сделку:</b>\n"
        "<code>{deal_link}</code>\n\n"
        "<i>Поделитесь этой ссылкой с покупателем/продавцом</i>"
    ),
    
    "requisites_saved": "✅ Реквизиты для {currency} сохранены!\n\n<code>{text}</code>\n\n📅 Дата добавления: {date}\n\nТеперь вы можете создавать сделки в этой валюте.",
    
    "payment_confirmed": (
        "✅ <b>Оплата подтверждена для сделки #{deal_id}</b>\n\n"
        "👤 <b>Покупатель:</b> @{buyer_username}\n"
        "📊 <b>Успешных сделок у покупателя:</b> {buyer_success_deals}\n"
        "⭐ <b>Рейтинг покупателя:</b> {buyer_rating}\n"
        "💰 <b>Сумма:</b> {amount} {currency}\n"
        "📝 <b>Описание:</b> {description}\n\n"
        "❗ <b>Пожалуйста, передайте NFT-подарок менеджеру бота для обработки:</b> {manager_username}\n\n"
        "⚠️ <b>Обратите внимание:</b>\n"
        "➤ Подарок необходимо передать именно менеджеру {manager_username}, а не покупателю напрямую.\n"
        "➤ Это стандартный процесс для автоматического завершения сделки через бота.\n\n"
        "<b>После отправки менеджеру:</b>\n"
        "Подтвердите действие кнопкой ниже:"
    ),
    
    "shipment_confirmed": (
        "✅ <b>Отправка NFT-подарка подтверждена!</b>\n\n"
        "📋 <b>Сделка #{deal_id} завершена</b>\n"
        "👤 <b>Покупатель:</b> @{buyer_username}\n"
        "💰 <b>Сумма:</b> {amount} {currency}\n"
        "📝 <b>NFT-подарок:</b> {description}\n"
        "⏰ <b>Время завершения:</b> {completion_time}\n\n"
        "💸 <b>Средства зачислены на ваш баланс!</b>\n"
        "✅ <b>Текущий баланс {currency}:</b> {balance}"
    ),
    
    "item_sent": (
        "🎉 <b>NFT-подарок по сделке #{deal_id} отправлен!</b>\n\n"
        "👤 <b>Продавец:</b> @{seller_username}\n"
        "💰 <b>Сумма:</b> {amount} {currency}\n"
        "📝 <b>NFT-подарок:</b> {description}\n"
        "⏰ <b>Время отправки:</b> {shipment_time}\n\n"
        "✅ <b>Сделка успешно завершена!</b>\n"
        "⭐ Оставьте отзыв о продавце в поддержке: {support_username}"
    ),
}

# Тексты на английском языке
TEXTS_EN = {
    "start": (
        "<b>Welcome to Playerok Gifts</b>️⃣\n\n"
        "Secure deals with guarantee\n\n"
        "🛡 <b>Fraud protection</b>\n"
        "💳 <b>Automatic fund holding</b>\n"
        "📊 <b>Transparent statistics</b>\n"
        "📞 <b>24/7 Support</b>\n"
        "📜 <b>Deal history</b>\n\n"
        "Select a section below:"
    ),
    
    "stats": (
        "📊 <b>Playerok Gifts Statistics</b>\n\n"
        "🤝 <b>Total deals:</b> 3127\n"
        "✅ <b>Successful deals:</b> 3041\n"
        "💰 <b>Total volume:</b> $27850\n"
        "⭐️ <b>Average rating:</b> 4.8/5.0\n"
        "🟢 <b>Online now:</b> 847\n\n"
        "📈 <b>Our advantages:</b>\n"
        "• 🔒 Guarantor service for all deals\n"
        "• ⚡️ Instant delivery of goods\n"
        "• 🛡️ Protection from fraudsters\n"
        "• 💎 Verified sellers\n"
        "• 📞 24/7 Support\n"
        "• ⭐️ 97.2% positive feedback\n\n"
        "📞 <b>Support:</b> @ManagerPlayrock\n\n"
        "<i>Statistics updated every 5 minutes</i>"
    ),
    
    "my_deals_empty": (
        "📊 <b>Your deals</b>\n\n"
        "🟡 <b>Active deals:</b> 0\n\n"
        "You don't have any active deals yet.\n"
        "Create your first deal!"
    ),
    
    "referral_stats": (
        "🎁 <b>Referral system</b>\n\n"
        "👥 <b>Your referrals:</b> 0\n"
        "🔗 <b>Your referral link:</b>\n"
        "https://t.me/PlayerokGiftsBot?start=ref_{ref_code}\n\n"
        "💎 <b>For each invited friend you get bonuses!</b>"
    ),
    
    "personal_ref_stats": (
        "📊 <b>Your referral statistics:</b>\n\n"
        "👥 <b>Number of referrals:</b> 0\n"
        "💰 <b>Bonuses earned:</b> 0 ₽\n"
        "👤 <b>Active referrals:</b> 0\n"
        "📅 <b>Invited this month:</b> 0"
    ),
    
    "share_text": (
        "📤 <b>Text for sharing:</b>\n\n"
        "Join Playerok Gifts! 🔥\n"
        "Secure P2P deals with guarantor\n\n"
        "https://t.me/PlayerokGiftsBot?start=ref_{ref_code}\n\n"
        "<i>Share this text with friends</i>"
    ),
    
    "deal_info": (
        "💳 <b>Deal information #{deal_id}</b>\n\n"
        "👤 <b>You are the buyer in the deal.</b>\n"
        "📌 <b>Seller:</b> @{seller_username} ({seller_id})\n"
        "📊 <b>Seller's successful deals:</b> {seller_success_deals}\n"
        "⭐ <b>Seller rating:</b> {seller_rating}\n\n"
        "• <b>You are buying:</b> {description}\n\n"
        "🏦 <b>Payment address:</b>\n"
        "{requisite}\n\n"
        "💰 <b>Amount to pay:</b> {amount} {currency}\n"
        "📝 <b>Payment comment (memo):</b> {payment_comment}\n\n"
        "⚠️ <b>Please verify the data before payment. Comment (memo) is required!</b>\n\n"
        "If you sent a transaction without a comment, fill out the form — {support_username}"
    ),
    
    "balance_info": "🔴 <b>WARNING!</b>\nYou don't have enough funds on your balance.\nYour balance: {balance} {currency}\nRequired: {amount} {currency}\nMissing: {missing} {currency}",
    
    "balance_ok": "🟢 <b>Balance checked</b>\nYou have enough funds on your balance: {balance} {currency}",
    
    "no_requisites": "⚠️ <b>Requisites are required to create a deal!</b>\n\nPlease add at least one payment method first.",
    
    "deal_created": (
        "✅ <b>Deal created!</b>\n\n"
        "📝 <b>Deal ID:</b> {deal_id}\n"
        "💰 <b>Type:</b> {deal_type}\n"
        "💎 <b>Currency:</b> {currency}\n"
        "🔢 <b>Amount:</b> {amount}\n"
        "📋 <b>Description:</b> {description}\n"
        "⏰ <b>Created:</b> {created_at}\n"
        "📅 <b>Active until:</b> {expires_at}\n\n"
        "🔗 <b>Deal link:</b>\n"
        "<code>{deal_link}</code>\n\n"
        "<i>Share this link with buyer/seller</i>"
    ),
    
    "requisites_saved": "✅ Requisites for {currency} saved!\n\n<code>{text}</code>\n\n📅 Date added: {date}\n\nNow you can create deals in this currency.",
    
    "payment_confirmed": (
        "✅ <b>Payment confirmed for deal #{deal_id}</b>\n\n"
        "👤 <b>Buyer:</b> @{buyer_username}\n"
        "📊 <b>Buyer's successful deals:</b> {buyer_success_deals}\n"
        "⭐ <b>Buyer rating:</b> {buyer_rating}\n"
        "💰 <b>Amount:</b> {amount} {currency}\n"
        "📝 <b>Description:</b> {description}\n\n"
        "❗ <b>Please transfer the NFT gift to the bot manager for processing:</b> {manager_username}\n\n"
        "⚠️ <b>Please note:</b>\n"
        "➤ The gift must be transferred specifically to the manager {manager_username}, not directly to the buyer.\n"
        "➤ This is a standard process for automatic deal completion through the bot.\n\n"
        "<b>After sending to the manager:</b>\n"
        "Confirm the action with the button below:"
    ),
    
    "shipment_confirmed": (
        "✅ <b>NFT gift shipment confirmed!</b>\n\n"
        "📋 <b>Deal #{deal_id} completed</b>\n"
        "👤 <b>Buyer:</b> @{buyer_username}\n"
        "💰 <b>Amount:</b> {amount} {currency}\n"
        "📝 <b>NFT gift:</b> {description}\n"
        "⏰ <b>Completion time:</b> {completion_time}\n\n"
        "💸 <b>Funds credited to your balance!</b>\n"
        "✅ <b>Current {currency} balance:</b> {balance}"
    ),
    
    "item_sent": (
        "🎉 <b>NFT gift for deal #{deal_id} has been sent!</b>\n\n"
        "👤 <b>Seller:</b> @{seller_username}\n"
        "💰 <b>Amount:</b> {amount} {currency}\n"
        "📝 <b>NFT gift:</b> {description}\n"
        "⏰ <b>Shipment time:</b> {shipment_time}\n\n"
        "✅ <b>Deal successfully completed!</b>\n"
        "⭐ Leave feedback about the seller in support: {support_username}"
    ),
}


TEXTS = {
    "ru": TEXTS_RU,
    "en": TEXTS_EN
}