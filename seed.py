import asyncio
from sqlalchemy import select
from app.database.init_engine import async_session
from app.database.models import Users, Tasks

async def main():
    async with async_session() as session:
        async with session.begin():
            tasks_data = [
                {
                    "name": "🍳 Фото завтрака",
                    "bot_answer": "Пришлите фото завтрака ☺️",
                    "type": "photo",
                    "description": "Фото завтрака / Тарелка с завтраком",
                    "points": 5,
                    "is_required": True,
                    "is_active": True,
                },
                {
                    "name": "🍲 Фото Обеда",
                    "bot_answer": "Пришлите фото обеда ☺️",
                    "type": "photo",
                    "description": "Фото обеда / Тарелка с обедом",
                    "points": 5,
                    "is_required": True,
                    "is_active": True,
                },
                {
                    "name": "💧 Норма воды",
                    "bot_answer": "Сколько воды вы сегодня выпили?",
                    "type": "text",
                    "description": "кол-во выпитой сегодня воды",
                    "points": 5,
                    "is_required": True,
                    "is_active": True,
                },
            ]

            for t in tasks_data:
                existing_task = await session.execute(
                    select(Tasks).where(Tasks.name == t["name"])
                )
                if not existing_task.scalars().first():
                    session.add(Tasks(**t))

asyncio.run(main())
