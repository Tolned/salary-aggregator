"""
Модуль для реализации Telegram-бота на базе aiogram.

Бот принимает текстовые сообщения с JSON-параметрами и возвращает JSON с результатами агрегации.
"""

import asyncio
import datetime
import json
import logging

from aiogram import Bot, Dispatcher, Router, types
from aiogram.filters import Command

from app.aggregation import aggregate_salaries
from app.config import BOT_TOKEN, COLLECTION_NAME
from app.db import get_database

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = Router()


# noinspection PyArgumentList
@router.message(Command("start"))
async def cmd_start(message: types.Message) -> None:
    """Обработчик команды /start."""
    await message.answer(
        "Привет! Отправь мне JSON в следующем формате:\n"
        '{"dt_from": "2022-09-01T00:00:00", "dt_upto": "2022-12-31T23:59:00", "group_type": "month"}'
    )


# noinspection PyArgumentList
@router.message()
async def handle_json(message: types.Message) -> None:
    """Обработчик текстовых сообщений с JSON-данными."""
    if not message.text:
        await message.answer("Пожалуйста, отправьте текстовое сообщение в формате JSON.")
        return

    user_id = message.from_user.id if message.from_user else "unknown"

    try:
        data = json.loads(message.text)
        dt_from = datetime.datetime.fromisoformat(data["dt_from"])
        dt_upto = datetime.datetime.fromisoformat(data["dt_upto"])
        group_type = data["group_type"]

        db = get_database()
        collection = db[COLLECTION_NAME]

        result = await aggregate_salaries(collection, dt_from, dt_upto, group_type)
        await message.answer(json.dumps(result))

    except Exception as e:
        logger.error(f"Error processing message from user {user_id}: {e}")
        await message.answer("Ошибка обработки данных. Проверьте формат JSON и корректность дат.")


async def main() -> None:
    """Запускает процесс polling для Telegram-бота."""
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN не задан в переменных окружения")

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    # noinspection PyArgumentList
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
