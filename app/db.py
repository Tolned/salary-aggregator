"""
Модуль для работы с базой данных MongoDB.

Использует библиотеку Motor для асинхронного взаимодействия с MongoDB.
"""

from typing import Any

import certifi
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import DB_NAME, MONGO_URL

_client: AsyncIOMotorClient[Any] | None = None
_db: AsyncIOMotorDatabase[Any] | None = None


def get_client() -> AsyncIOMotorClient[Any]:
    """Возвращает экземпляр асинхронного клиента MongoDB (Singleton)."""
    global _client
    client = _client
    if client is None:
        if "mongodb+srv" in MONGO_URL:
            client = AsyncIOMotorClient(MONGO_URL, tlsCAFile=certifi.where())
        else:
            client = AsyncIOMotorClient(MONGO_URL)
        _client = client
    return client


def get_database() -> AsyncIOMotorDatabase[Any]:
    """Возвращает объект базы данных MongoDB."""
    global _db
    db = _db
    if db is None:
        client = get_client()
        db = client[DB_NAME]
        _db = db
    return db
