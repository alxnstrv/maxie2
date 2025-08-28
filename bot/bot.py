import asyncio
import logging
from pathlib import Path
from typing import List

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InputMediaPhoto, FSInputFile
from aiogram.client.default import DefaultBotProperties

from db import init_db, add_user, get_all_users
from config import BOT_TOKEN

logs = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

async def on_startup():
    print("Инициализация базы данных...")
    init_db()
    print("База данных инициализирована!")

# Bot and Dispatcher
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode='HTML'))
dp = Dispatcher()

@dp.message(Command('start'))
async def cmd_start(message: types.Message):
    user = message.from_user
    print(f"Новый пользователь: {user.id} (@{user.username})")
    add_user(user.id, user.username or '', user.first_name or '', user.last_name or '')
    await message.answer('Meow! Я Макси 🐾\nЯ тут, чтобы твой английский никогда не засыпал. \n\nСкучные академичные фразы оставим в прошлом — я буду несколько раз в неделю подкидывать тебе живые словечки из мемов, чатов и трендов. Будешь понимать сленг(и не только) и говорить так, как общаются реальные люди 🤙🏻')

async def broadcast_message(title: str, description: str, image_paths: List[str]):
    users = get_all_users()
    text = ''
    if title:
        text += f'<b>{title}</b>\n'
    text += description

    semaphore = asyncio.Semaphore(4)

    async def send_to_user(user_id: int):
        async with semaphore:
            try:
                if image_paths and all(Path(img).exists() for img in image_paths):
                    media = []
                    for idx, img_path in enumerate(image_paths):
                        if idx == 0 and text.strip():
                            media.append(
                                InputMediaPhoto(
                                    media=FSInputFile(img_path),
                                    caption=text,
                                    parse_mode='HTML'
                                )
                            )
                        else:
                            media.append(InputMediaPhoto(media=FSInputFile(img_path)))
                    await bot.send_media_group(chat_id=user_id, media=media)
                    logs.info(f'Отправлена медиа группа пользователю {user_id}')
                elif text.strip():
                    await bot.send_message(chat_id=user_id, text=text)
                    logs.info(f'Отправлен текст пользователю {user_id}')
                else:
                    logs.info(f'Нет контента для пользователя {user_id}')
            except Exception as e:
                logs.exception(f'Не удалось отправить сообщение {user_id}: {e}')
            await asyncio.sleep(0.25)

    tasks = [send_to_user(uid) for uid in users]
    if tasks:
        await asyncio.gather(*tasks)

if __name__ == '__main__':
    print("Запуск бота...")
    print(f"Токен: {BOT_TOKEN[:10]}...")
    asyncio.run(on_startup())
    print("Бот запущен! Напишите /start в Telegram")
    dp.run_polling(bot)
