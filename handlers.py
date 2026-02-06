from aiogram import types, Dispatcher
from aiogram.dispatcher.filters import Text
from config import CHANNEL_ID
from keyboards import get_subscribe_keyboard, get_check_keyboard, get_main_keyboard
import aiohttp
from config import YANDEX_METRIKA_ID
import time
import random

async def send_metrika_event(user_id: int, event_name: str):
    """
    Отправка события в Яндекс.Метрику с эмуляцией реального браузера
    """
    try:
        url = f"https://mc.yandex.ru/watch/{YANDEX_METRIKA_ID}"
        
        # 1. Генерируем уникальный ID пользователя для Метрики (uid)
        # Формат _ym_uid: timestamp (10 цифр) + random (9 цифр)
        # Мы используем user_id, чтобы Метрика понимала, что это один и тот же человек
        ts = str(int(time.time()))
        # Делаем псевдо-случайное число на основе user_id, чтобы оно было постоянным для юзера
        uid_postfix = str(user_id).ljust(9, '0')[:9] 
        ym_uid = f"{ts}{uid_postfix}"

        # 2. Настраиваем заголовки (притворяемся браузером Chrome)
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
            'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
            'Cookie': f'_ym_uid={ym_uid}; _ym_d={ts};'
        }

        # 3. Параметры запроса
        params = {
            'page-url': f'https://t.me/bot?user_id={user_id}&event={event_name}',
            'page-ref': 'telegram_bot',
            'browser-info': 'ar:1:vf:1920x1080:s:1920x1080x24:sk:1:fp:123', # Эмуляция экрана
            'wmode': '7',  # Технический параметр
        }
        
        # Если это цель (конверсия)
        if event_name in ['subscription_confirmed', 'bot_start', 'already_subscribed',
                          'subscription_button_shown', 'check_subscription_clicked', 'subscription_not_found',
                          'go_to_channel_clicked']:
            # Важный момент: для целей нужно передавать параметр page-url именно так
            goal_params = params.copy()
            # Добавляем инфо о цели в URL
            goal_params['page-url'] = f"goal://t.me/bot/{event_name}"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=goal_params, headers=headers, allow_redirects=True) as resp:
                    # Статус 200 = ОК, 302 = Тоже ОК (если редирект на пиксель)
                    print(f"📊 Метрика [{resp.status}]: {event_name} (user: {user_id})")

    except Exception as e:
        print(f"❌ Ошибка отправки в Метрику: {e}")

async def check_subscription(user_id: int, bot) -> bool:
    """Проверка подписки пользователя на канал"""
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        return member.status in ['member', 'administrator', 'creator']
    except Exception as e:
        print(f"Ошибка проверки подписки: {e}")
        return False

async def cmd_start(message: types.Message):
    """Обработчик команды /start и кнопки Старт"""
    # Получаем ID пользователя из объекта сообщения
    user_id = message.from_user.id
    
    # Отправка события "старт бота" в Метрику
    await send_metrika_event(user_id, 'bot_start')
    
    # Проверяем подписку
    is_subscribed = await check_subscription(user_id, message.bot)
    
    # Постоянная клавиатура с кнопкой Старт
    main_keyboard = get_main_keyboard()
    
    if is_subscribed:
        await send_metrika_event(user_id, 'already_subscribed')
        await message.answer(
            "✅ Вы уже подписаны на наш канал!\n\n",
            reply_markup=main_keyboard
        )
    else:
        await message.answer(
            "👋 Привет! Чтобы пользоваться ботом, подпишитесь на наш канал:",
            reply_markup=get_subscribe_keyboard()
        )
        # Также устанавливаем постоянную клавиатуру
        await message.answer(
            "Используйте кнопку ниже для повторного запуска:",
            reply_markup=main_keyboard
        )

async def check_subscription_callback(callback_query: types.CallbackQuery):
    """Обработчик проверки подписки"""
    # Получаем ID пользователя из объекта callback_query (нажатие кнопки)
    user_id = callback_query.from_user.id
    
    is_subscribed = await check_subscription(user_id, callback_query.bot)
    
    if is_subscribed:
        # Отправка конверсии в Яндекс.Метрику
        await send_metrika_event(user_id, 'subscription_confirmed')
        
        await callback_query.message.edit_text(
            "✅ Отлично! Вы подписались на канал!\n\n"
            "Теперь вам доступен весь функционал бота."
        )
        await callback_query.answer("✅ Подписка подтверждена!")
        # Устанавливаем постоянную клавиатуру
        await callback_query.bot.send_message(
            chat_id=user_id,
            text="Используйте кнопку ниже для запуска:",
            reply_markup=get_main_keyboard()
        )
    else:
        await callback_query.answer(
            "❌ Вы ещё не подписались на канал!",
            show_alert=True
        )
        await callback_query.message.edit_text(
            "❌ Подписка не обнаружена.\n\n"
            "Пожалуйста, подпишитесь на канал и нажмите кнопку проверки:",
            reply_markup=get_subscribe_keyboard()
        )

async def text_start_handler(message: types.Message):
    """Обработчик текстовой кнопки Старт"""
    # Вызываем ту же логику, что и для команды /start
    await cmd_start(message)

async def go_to_channel_handler(message: types.Message):
    """Обработчик кнопки Перейти на канал"""
    user_id = message.from_user.id
    
    # Отправляем событие в Метрику
    #await send_metrika_event(user_id, 'go_to_channel_clicked')
    
    # Определяем формат ссылки для перехода на канал
    from config import CHANNEL_ID, CHANNEL_LINK
    
    if CHANNEL_ID.startswith('@'):
        channel_username = CHANNEL_ID[1:]  # Убираем @
        channel_link = f"https://t.me/{channel_username}"
    else:
        channel_link = CHANNEL_LINK
    
    # Отправляем сообщение со ссылкой на канал
    await message.answer(
        f"📺 Перейдите на наш канал:\n\n{channel_link}",
        reply_markup=get_main_keyboard()
    )

def register_handlers(dp: Dispatcher):
    """Регистрация всех обработчиков"""
    # Обработчик команды /start
    dp.register_message_handler(cmd_start, commands=['start'])
    # Обработчик текстовой кнопки "Старт" или "старт"
    dp.register_message_handler(text_start_handler, Text(equals=['🚀 Старт', 'Старт', 'старт'], ignore_case=True))
    # Обработчик кнопки "Перейти на канал"
    dp.register_message_handler(
        go_to_channel_handler, 
        Text(equals=['📺 Перейти на канал', 'Перейти на канал', 'перейти на канал'], ignore_case=True)
    )
    # Обработчик callback для проверки подписки
    dp.register_callback_query_handler(
        check_subscription_callback,
        Text(equals='check_subscription')
    )