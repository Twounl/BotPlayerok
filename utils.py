# utils.py
from datetime import datetime
import random
import string

def generate_deal_id() -> str:
    """Генерация уникального ID сделки"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))

def generate_ref_code() -> str:
    """Генерация реферального кода"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))

def generate_payment_comment(deal_id: str) -> str:
    """Генерация комментария для платежа"""
    return deal_id

def get_deal_status_text(status: str) -> str:
    """Получение текста статуса сделки с иконкой"""
    status_map = {
        'Активна': '🟢 Активна',
        'оплачена': '💰 Оплачена',
        'завершена': '✅ Завершена',
        'отменена': '❌ Отменена'
    }
    return status_map.get(status, f"❓ {status}")