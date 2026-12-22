"""
Точка входа для веб-приложения FastAPI.

Предоставляет REST API эндпоинт для агрегации данных.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import datetime
from app.db import get_database
from app.aggregation import aggregate_salaries

app = FastAPI(
    title="TA5 Salary Aggregator API",
    description="API для агрегации статистических данных о зарплатах сотрудников.",
    version=".gitignore.0.0"
)


class AggregationRequest(BaseModel):
    """Модель запроса для агрегации данных."""
    dt_from: str
    dt_upto: str
    group_type: str


@app.post("/aggregate")
async def aggregate_endpoint(request: AggregationRequest):
    """
    Эндпоинт для получения агрегированных данных о выплатах.

    Args:
        request: Объект запроса с датами и типом группировки.

    Returns:
        Dict: Агрегированные данные (dataset и labels).

    Raises:
        HTTPException: При неверном формате даты или типа группировки.
    """
    try:
        dt_from = datetime.datetime.fromisoformat(request.dt_from)
        dt_upto = datetime.datetime.fromisoformat(request.dt_upto)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Please use ISO 8601.")

    if request.group_type not in ["hour", "day", "month"]:
        raise HTTPException(status_code=400, detail="group_type must be 'hour', 'day', or 'month'.")

    db = get_database()
    collection = db["sample_collection"]

    result = await aggregate_salaries(collection, dt_from, dt_upto, request.group_type)
    return result
