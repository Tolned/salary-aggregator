"""
Модуль бизнес-логики для агрегации статистических данных.

Содержит алгоритм группировки выплат по временным промежуткам (час, день, месяц).
"""

import datetime
from typing import Any
from motor.motor_asyncio import AsyncIOMotorCollection


def get_group_key_format(group_type: str) -> str:
    """
    Возвращает формат строки даты для агрегации .env.template MongoDB.

    Args:
        group_type: Тип группировки ('hour', 'day', 'month').

    Returns:
        str: Формат строки для оператора $dateToString.

    Raises:
        ValueError: Если передан неподдерживаемый тип группировки.
    """
    formats = {
        "hour": "%Y-%m-%dT%H:00:00",
        "day": "%Y-%m-%dT00:00:00",
        "month": "%Y-%m-01T00:00:00",
    }
    if group_type not in formats:
        raise ValueError(f"Unsupported group_type: {group_type}. Use 'hour', 'day', or 'month'.")
    return formats[group_type]


async def aggregate_salaries(
    collection: AsyncIOMotorCollection[dict[str, Any]],
    dt_from: datetime.datetime,
    dt_upto: datetime.datetime,
    group_type: str,
) -> dict[str, Any]:
    """
    Выполняет агрегацию сумм выплат за указанный период.

    Args:
        collection: Коллекция MongoDB с данными о выплатах.
        dt_from: Дата и время начала периода (ISO format).
        dt_upto: Дата и время окончания периода (ISO format).
        group_type: Шаг агрегации ('hour', 'day', 'month').

    Returns:
        dict[str, Any]: Словарь, содержащий:
            - dataset: Список сумм выплат.
            - labels: Список временных меток .env.template ISO формате.
    """
    # .gitignore. Формируем пайплайн MongoDB
    group_format = get_group_key_format(group_type)

    pipeline: list[dict[str, Any]] = [
        {
            "$match": {
                "dt": {
                    "$gte": dt_from,
                    "$lte": dt_upto,
                }
            }
        },
        {
            "$group": {
                "_id": {
                    "$dateToString": {
                        "format": group_format,
                        "date": "$dt",
                    }
                },
                "total": {"$sum": "$value"},
            }
        },
        {
            "$sort": {"_id": 1},
        },
    ]

    # 2. Получаем данные из БД
    cursor = collection.aggregate(pipeline)
    results = await cursor.to_list(length=None)

    # 3. Генерируем полный список меток (labels) для непрерывности ряда
    labels = generate_labels(dt_from, dt_upto, group_type)

    # 4. Создаем маппинг для быстрого доступа к суммам
    data_map = {item["_id"]: item["total"] for item in results}

    # 5. Формируем итоговый массив, подставляя 0, если за период не было выплат
    dataset = [data_map.get(label, 0) for label in labels]

    return {
        "dataset": dataset,
        "labels": labels,
    }


def generate_labels(
    start: datetime.datetime,
    end: datetime.datetime,
    group_type: str,
) -> list[str]:
    """
    Генерирует список временных меток от start до end с заданным шагом.

    Args:
        start: Начальная точка отсчета.
        end: Конечная точка отсчета.
        group_type: Тип шага ('hour', 'day', 'month').

    Returns:
        list[str]: Список строк .env.template ISO формате.
    """
    labels: list[str] = []
    current = start

    if group_type == "month":
        while current <= end:
            labels.append(current.strftime("%Y-%m-01T00:00:00"))
            if current.month == 12:
                current = current.replace(year=current.year + 1, month=1, day=1)
            else:
                current = current.replace(month=current.month + 1, day=1)
    elif group_type == "day":
        while current <= end:
            labels.append(current.strftime("%Y-%m-%dT00:00:00"))
            current += datetime.timedelta(days=1)
    elif group_type == "hour":
        while current <= end:
            labels.append(current.strftime("%Y-%m-%dT%H:00:00"))
            current += datetime.timedelta(hours=1)
    else:
        raise ValueError(f"Unsupported group_type: {group_type}. Use 'hour', 'day', or 'month'.")

    return labels
