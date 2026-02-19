import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from config import BOT_TOKEN, AUTHORIZED_CHAT
from celery import Celery
import os

REDIS_URL = os.getenv("REDIS_URL")

celery = Celery(
    "tasks",
    broker=REDIS_URL,
    backend=REDIS_URL
)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def is_authorized(message: types.Message):
    return message.chat.id == AUTHORIZED_CHAT


@dp.message(Command("start"))
async def start(message: types.Message):
    if not is_authorized(message):
        return
    await message.answer("✅ AutoRecon Bot Online")


@dp.message(Command("scan"))
async def scan(message: types.Message):
    if not is_authorized(message):
        return

    args = message.text.split()

    if len(args) < 2:
        await message.answer("Usage: /scan target.com")
        return

    target = args[1]

    celery.send_task("tasks.run_scan", args=[target])

    await message.answer(f"🚀 Scan started: {target}")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
