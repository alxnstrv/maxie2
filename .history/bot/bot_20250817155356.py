import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from db import init_db, add_user
from config import BOT_TOKEN

async def on_startup():
    init_db()

bot = Bot(token=BOT_TOKEN, parse_mode='HTML')
dp = Dispatcher()

@dp.message(Command('start'))
async def cmd_start(message: types.Message):
    user = message.from_user
    add_user(user.id, user.username or '', user.first_name or '', user.last_name or '')
    await message.answer('Вы подписаны на рассылку!')

if __name__ == '__main__':
    asyncio.run(on_startup())
    dp.run_polling(bot)
