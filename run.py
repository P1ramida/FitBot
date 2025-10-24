import asyncio
import os

from aiogram import Bot, Dispatcher

from app.database.core import get_tasks
from app.handlers import router

from app.config import CONFIG

BOT_TOKEN = CONFIG.bot.BOT_TOKEN

bot = Bot(token=BOT_TOKEN)


dp = Dispatcher()


async def main():
    tasks = await get_tasks()
    bot.tasks = {task.get("id"): task for task in tasks}
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
