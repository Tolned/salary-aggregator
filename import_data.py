"""
Скрипт для первичного импорта данных из BSON-дампа в MongoDB.

Читает sample_collection.bson и sample_collection.metadata.json,
создаёт индексы и загружает документы в коллекцию.
"""

import asyncio
import json
from pathlib import Path
import bson
import certifi
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import COLLECTION_NAME, DB_NAME, MONGO_URL


async def import_data() -> None:
    """Загружает данные из BSON-файла и применяет метаданные в MongoDB."""
    print(f"Подключение к MongoDB: {MONGO_URL}")

    if "mongodb+srv" in MONGO_URL:
        client = AsyncIOMotorClient(MONGO_URL, tlsCAFile=certifi.where())
    else:
        client = AsyncIOMotorClient(MONGO_URL)

    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    bson_path = Path("sample_collection.bson")
    meta_path = Path("sample_collection.metadata.json")

    if not bson_path.exists():
        raise FileNotFoundError(f"Файл не найден: {bson_path}")

    print("Очистка существующей коллекции...")
    await collection.drop()

    if meta_path.exists():
        metadata = json.loads(meta_path.read_text(encoding="utf-8"))
        for index in metadata.get("indexes", []):
            key = list(index["key"].items())
            name = index.get("name")
            if name != "_id_":
                await collection.create_index(key, name=name)
        print("Метаданные и индексы применены.")

    print("Чтение BSON-файла...")
    raw_data = bson_path.read_bytes()
    documents = bson.decode_all(raw_data)

    if documents:
        print(f"Загрузка {len(documents)} документов в базу данных...")
        await collection.insert_many(documents)
        print("Импорт успешно завершён!")
    else:
        print("Файл BSON пуст.")

    client.close()


if __name__ == "__main__":
    asyncio.run(import_data())
