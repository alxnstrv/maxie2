import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from db import init_db, add_user, get_all_users
from config import BOT_TOKEN
from aiogram.types import InputMediaPhoto
from aiogram.client.default import DefaultBotProperties

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def on_startup():
    print("Инициализация базы данных...")
    init_db()
    print("База данных инициализирована!")

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode='HTML'))
dp = Dispatcher()

@dp.message(Command('start'))
async def cmd_start(message: types.Message):
    user = message.from_user
    print(f"Новый пользователь: {user.id} (@{user.username})")
    add_user(user.id, user.username or '', user.first_name or '', user.last_name or '')
    await message.answer('Вы подписаны на рассылку!')

async def broadcast_message(title: str, description: str, image_paths: list[str]):
    users = get_all_users()
    text = ''
    if title:
        text += f'<b>{title}</b>\n'
    text += description
    print(f"Отправка рассылки {len(users)} пользователям...")
    for user_id in users:
        try:
            if image_paths:
                media = [InputMediaPhoto(open(img, 'rb')) for img in image_paths]
                media[0].caption = text
                media[0].parse_mode = 'HTML'
                await bot.send_media_group(chat_id=user_id, media=media)
            else:
                await bot.send_message(chat_id=user_id, text=text, parse_mode='HTML')
        except Exception as e:
            print(f'Не удалось отправить сообщение {user_id}: {e}')

if __name__ == '__main__':
    print("Запуск бота...")
    print(f"Токен: {BOT_TOKEN[:10]}...")
    asyncio.run(on_startup())
    print("Бот запущен! Напишите /start в Telegram")
    dp.run_polling(bot)
