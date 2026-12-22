"""
Модуль бизнес-логики для агрегации статистических данных.

Содержит алгоритм группировки выплат по временным промежуткам (час, день, месяц).
"""

import datetime
from typing import Any

from motor.motor_asyncio import AsyncIOMotorCollection


def get_group_key_format(group_type: str) -> str:
    """Возвращает формат строки даты для агрегации в MongoDB."""
    formats = {
        "hour": "%Y-%m-%dT%H:00:00",
        "day": "%Y-%m-%dT00:00:00",
        "month": "%Y-%m-01T00:00:00",
    }
    if group_type not in formats:
        raise ValueError(f"Unsupported group_type: {group_type}. Use 'hour', 'day', or 'month'.")
    return formats[group_type]


def generate_labels(
    start: datetime.datetime,
    end: datetime.datetime,
    group_type: str,
) -> list[str]:
    """Генерирует список временных меток от start до end с заданным шагом."""
    labels: list[str] = []

    if group_type == "month":
        current = start.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end_bound = end.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        while current <= end_bound:
            labels.append(current.strftime("%Y-%m-01T00:00:00"))
            if current.month == 12:
                current = current.replace(year=current.year + 1, month=1)
            else:
                current = current.replace(month=current.month + 1)
    elif group_type == "day":
        current = start.replace(hour=0, minute=0, second=0, microsecond=0)
        end_bound = end.replace(hour=0, minute=0, second=0, microsecond=0)
        while current <= end_bound:
            labels.append(current.strftime("%Y-%m-%dT00:00:00"))
            current += datetime.timedelta(days=1)
    elif group_type == "hour":
        current = start.replace(minute=0, second=0, microsecond=0)
        end_bound = end.replace(minute=0, second=0, microsecond=0)
        while current <= end_bound:
            labels.append(current.strftime("%Y-%m-%dT%H:00:00"))
            current += datetime.timedelta(hours=1)
    else:
        raise ValueError(f"Unsupported group_type: {group_type}. Use 'hour', 'day', or 'month'.")

    return labels


async def aggregate_salaries(
    collection: AsyncIOMotorCollection[dict[str, Any]],
    dt_from: datetime.datetime,
    dt_upto: datetime.datetime,
    group_type: str,
) -> dict[str, Any]:
    """Выполняет агрегацию сумм выплат за указанный период."""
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

    cursor = collection.aggregate(pipeline)
    results = await cursor.to_list(length=None)

    labels = generate_labels(dt_from, dt_upto, group_type)
    data_map = {item["_id"]: item["total"] for item in results}
    dataset = [data_map.get(label, 0) for label in labels]

    return {
        "dataset": dataset,
        "labels": labels,
    }
