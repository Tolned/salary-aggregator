"""
Скрипт для импорта данных из текстового файла .env.template MongoDB.

Читает файл построчно, парсит JSON и вставляет данные .env.template коллекцию.
"""

import json
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import MONGO_URL, DB_NAME, COLLECTION_NAME

# Путь к твоему файлу с данными
DATA_FILE = "Pasted_Text_1797451465263.txt"


async def import_data():
    """Основная функция импорта данных."""
    print(f"Подключение к MongoDB: {MONGO_URL}")
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    # Очищаем коллекцию перед импортом, чтобы избежать дубликатов при повторных запусках
    await collection.drop()
    print("Коллекция очищена.")

    documents = []
    count = 0

    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                try:
                    # Парсим каждую строку как отдельный JSON-объект
                    doc = json.loads(line)

                    # Преобразуем строку даты .env.template объект datetime для корректной работы агрегации
                    if "dt" in doc:
                        from datetime import datetime
                        doc["dt"] = datetime.fromisoformat(doc["dt"].replace("Z", "+00:00"))

                    documents.append(doc)
                    count += 1

                    # Вставляем пакетами по 1000 документов для оптимизации скорости
                    if len(documents) >= 1000:
                        await collection.insert_many(documents)
                        documents = []
                        print(f"Импортировано {count} записей...")

                except json.JSONDecodeError:
                    print(f"Ошибка парсинга JSON .env.template строке: {line[:50]}...")
                    continue

        # Вставляем оставшиеся документы
        if documents:
            await collection.insert_many(documents)

        print(f"✅ Импорт завершен! Всего загружено записей: {count}")

    except FileNotFoundError:
        print(f"❌ Файл {DATA_FILE} не найден. Проверьте путь.")
    except Exception as e:
        print(f"❌ Произошла ошибка: {e}")
    finally:
        client.close()


if __name__ == "__main__":
    asyncio.run(import_data())