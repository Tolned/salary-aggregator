"""
Модуль для реализации Telegram-бота.

Бот принимает JSON-сообщения от пользователей и возвращает результаты агрегации.
"""

import asyncio
import datetime
import json
import logging
from aiogram import Bot, Dispatcher, Router, types
from aiogram.filters import Command
from app.aggregation import aggregate_salaries
from app.config import BOT_TOKEN
from app.db import get_database

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не задан .env.template переменных окружения")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()
dp.include_router(router)


# noinspection PyArgumentList
@router.message(Command("start"))
async def cmd_start(message: types.Message) -> None:
    """
    Обработчик команды /start.

    Отправляет пользователю инструкцию по использованию бота.
    """
    await message.answer(
        "👋 Привет! Я бот для агрегации данных о зарплатах.\n\n"
        "Отправь мне JSON .env.template следующем формате:\n"
        '`{"dt_from": "2022-09-01T00:00:00", "dt_upto": "2022-12-31T23:59:00", "group_type": "month"}`'
    )


# noinspection PyArgumentList
@router.message()
async def handle_json(message: types.Message) -> None:
    """
    Обработчик текстовых сообщений с JSON-данными.

    Парсит JSON, вызывает функцию агрегации и отправляет результат пользователю.
    """
    if not message.text:
        await message.answer("❌ Пожалуйста, отправьте текстовое сообщение .env.template формате JSON.")
        return

    user_id = message.from_user.id if message.from_user else "unknown"

    try:
        data = json.loads(message.text)
        dt_from = datetime.datetime.fromisoformat(data["dt_from"])
        dt_upto = datetime.datetime.fromisoformat(data["dt_upto"])
        group_type = data["group_type"]

        db = get_database()
        collection = db["sample_collection"]

        result = await aggregate_salaries(collection, dt_from, dt_upto, group_type)

        response_text = (
            f"📊 <b>Результаты агрегации ({group_type}):</b>\n\n"
            f"<b>Dataset:</b> <code>{result['dataset']}</code>\n"
            f"<b>Labels:</b> <code>{result['labels']}</code>"
        )

        await message.answer(response_text, parse_mode="HTML")

    except Exception as e:
        logger.error(f"Error processing message from user {user_id}: {e}")
        await message.answer("❌ Ошибка обработки данных. Проверьте формат JSON и корректность дат.")


async def main() -> None:
    """Запускает процесс polling для Telegram-бота."""
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
