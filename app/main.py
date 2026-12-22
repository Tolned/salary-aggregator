"""
Точка входа для веб-приложения FastAPI.

Предоставляет REST API эндпоинт для агрегации данных и Swagger UI документацию.
"""

import datetime
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.aggregation import aggregate_salaries
from app.config import COLLECTION_NAME
from app.db import get_database

app = FastAPI(
    title="TA5 Salary Aggregator API",
    description="API для агрегации статистических данных о зарплатах сотрудников по временным промежуткам.",
    version="1.0.0",
)


class AggregationRequest(BaseModel):
    """Модель запроса для агрегации данных."""

    dt_from: str = Field(..., examples=["2022-09-01T00:00:00"], description="Дата и время начала в ISO формате")
    dt_upto: str = Field(..., examples=["2022-12-31T23:59:00"], description="Дата и время окончания в ISO формате")
    group_type: Literal["hour", "day", "month"] = Field(
        ..., examples=["month"], description="Тип группировки: hour, day или month"
    )


class AggregationResponse(BaseModel):
    """Модель ответа с агрегированными данными."""

    dataset: list[int | float] = Field(..., examples=[list((5906586, 5515874, 5889803, 6092634))])
    labels: list[str] = Field(
        ..., examples=[["2022-09-01T00:00:00", "2022-10-01T00:00:00", "2022-11-01T00:00:00", "2022-12-01T00:00:00"]]
    )


@app.post("/aggregate", response_model=AggregationResponse, summary="Агрегация выплат за период")
async def aggregate_endpoint(request: AggregationRequest) -> dict[str, list]:
    """
    Эндпоинт для получения агрегированных данных о выплатах.

    Принимает границы периода в формате ISO 8601 и тип группировки (`hour`, `day`, `month`).
    Возвращает словарь с массивами `dataset` и `labels`.
    """
    try:
        dt_from = datetime.datetime.fromisoformat(request.dt_from)
        dt_upto = datetime.datetime.fromisoformat(request.dt_upto)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Please use ISO 8601.")

    if dt_from > dt_upto:
        raise HTTPException(status_code=400, detail="dt_from must be less than or equal to dt_upto.")

    db = get_database()
    collection = db[COLLECTION_NAME]

    result = await aggregate_salaries(collection, dt_from, dt_upto, request.group_type)
    return result
