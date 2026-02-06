import sys
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.utils import executor
from config import BOT_TOKEN
from handlers import register_handlers

# Исправление ошибки ServerDisconnectedError на Windows
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Настройка логирования
logging.basicConfig(level=logging.INFO)

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)

# Регистрация обработчиков
register_handlers(dp)

if __name__ == '__main__':
    print("Бот запущен...")
    executor.start_polling(dp, skip_updates=True)