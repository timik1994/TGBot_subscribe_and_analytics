import os
from dotenv import load_dotenv

load_dotenv('bot.env')

BOT_TOKEN = os.getenv('BOT_TOKEN')
CHANNEL_ID = os.getenv('CHANNEL_ID')  # Например: @channel или -1001234567890
CHANNEL_LINK = os.getenv('CHANNEL_LINK')
YANDEX_METRIKA_ID = os.getenv('YANDEX_METRIKA_ID')