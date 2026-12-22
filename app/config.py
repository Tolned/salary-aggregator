"""
Модуль конфигурации приложения.

Содержит настройки для подключения к базе данных MongoDB и токена Telegram-бота.
Значения загружаются из переменных окружения для безопасности.
"""

import os
from dotenv import load_dotenv

# Загружаем переменные из .env файла
load_dotenv()

# ✅ Best Practice: Используем os.getenv с дефолтными значениями для локальной разработки
MONGO_URL: str = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME: str = os.getenv("DB_NAME", "sampleDB")
COLLECTION_NAME: str = os.getenv("COLLECTION_NAME", "sample_collection")
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
