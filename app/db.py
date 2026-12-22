"""
Модуль для работы с базой данных MongoDB.

Использует библиотеку Motor для асинхронного взаимодействия с MongoDB.
"""

from typing import Any
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.config import MONGO_URL, DB_NAME

# Глобальный клиент для переиспользования соединения
_client: AsyncIOMotorClient[Any] | None = None
_db: AsyncIOMotorDatabase[Any] | None = None


def get_client() -> AsyncIOMotorClient[Any]:
    """
    Возвращает экземпляр асинхронного клиента MongoDB.

    Реализует паттерн Singleton для предотвращения создания множественных соединений.

    Returns:
        AsyncIOMotorClient: Экземпляр клиента MongoDB.
    """
    global _client
    client = _client
    if client is None:
        client = AsyncIOMotorClient(MONGO_URL)
        _client = client
    return client


def get_database() -> AsyncIOMotorDatabase[Any]:
    """
    Возвращает объект базы данных.

    Returns:
        AsyncIOMotorDatabase: Экземпляр базы данных для выполнения запросов.
    """
    global _db
    db = _db
    if db is None:
        client = get_client()
        db = client[DB_NAME]
        _db = db
    return db
