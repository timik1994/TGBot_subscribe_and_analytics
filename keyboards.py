from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from config import CHANNEL_LINK, CHANNEL_ID

def get_main_keyboard():
    """Постоянная клавиатура с кнопками Старт и Перейти на канал"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=False)
    # Добавляем обе кнопки в один ряд
    keyboard.row(
        KeyboardButton("🚀 Старт"),
        KeyboardButton("📺 Перейти на канал")
    )
    return keyboard

def get_subscribe_keyboard():
    """Клавиатура с кнопкой подписки"""
    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(
        InlineKeyboardButton(text="📢 Подписаться на канал", url=CHANNEL_LINK),
        InlineKeyboardButton(text="✅ Проверить подписку", callback_data="check_subscription")
    )
    return keyboard

def get_check_keyboard():
    """Клавиатура для повторной проверки"""
    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(
        InlineKeyboardButton(text="🔄 Проверить снова", callback_data="check_subscription")
    )
    return keyboard