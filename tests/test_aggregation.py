"""
Модуль тестирования логики агрегации.

Проверяет корректность генерации временных меток и работу алгоритма суммирования.
"""

import datetime
from unittest.mock import AsyncMock, MagicMock
import pytest
from app.aggregation import aggregate_salaries, generate_labels, get_group_key_format


class TestGenerateLabels:
    """Тесты для функции generate_labels."""

    def test_hourly_labels(self) -> None:
        """Проверка генерации почасовых меток."""
        start = datetime.datetime(2022, 2, 1, 0, 0, 0)
        end = datetime.datetime(2022, 2, 1, 2, 0, 0)
        labels = generate_labels(start, end, "hour")

        assert len(labels) == 3
        assert labels[0] == "2022-02-01T00:00:00"
        assert labels[-1] == "2022-02-01T02:00:00"

    def test_daily_labels(self) -> None:
        """Проверка генерации ежедневных меток."""
        start = datetime.datetime(2022, 10, 1, 0, 0, 0)
        end = datetime.datetime(2022, 10, 3, 0, 0, 0)
        labels = generate_labels(start, end, "day")

        assert len(labels) == 3
        assert labels[0] == "2022-10-01T00:00:00"
        assert labels[-1] == "2022-10-03T00:00:00"

    def test_monthly_labels_cross_year(self) -> None:
        """Проверка генерации ежемесячных меток через границу года."""
        start = datetime.datetime(2022, 11, 1, 0, 0, 0)
        end = datetime.datetime(2023, 1, 1, 0, 0, 0)
        labels = generate_labels(start, end, "month")

        assert len(labels) == 3
        assert labels[0] == "2022-11-01T00:00:00"
        assert labels[1] == "2022-12-01T00:00:00"
        assert labels[2] == "2023-01-01T00:00:00"


class TestAggregateSalaries:
    """Тесты для функции aggregate_salaries."""

    @pytest.mark.asyncio
    async def test_aggregation_with_data(self) -> None:
        """Проверка агрегации при наличии данных .env.template БД."""
        mock_collection = MagicMock()

        mock_cursor = AsyncMock()
        mock_cursor.to_list = AsyncMock(
            return_value=[
                {"_id": "2022-09-01T00:00:00", "total": 100},
                {"_id": "2022-10-01T00:00:00", "total": 200},
            ]
        )
        mock_collection.aggregate = MagicMock(return_value=mock_cursor)

        dt_from = datetime.datetime(2022, 9, 1)
        dt_upto = datetime.datetime(2022, 10, 1)

        result = await aggregate_salaries(mock_collection, dt_from, dt_upto, "month")

        assert result["dataset"] == [100, 200]
        assert len(result["labels"]) == 2

    @pytest.mark.asyncio
    async def test_aggregation_with_gaps(self) -> None:
        """Проверка заполнения нулями периодов без данных."""
        mock_collection = MagicMock()
        mock_cursor = AsyncMock()
        mock_cursor.to_list = AsyncMock(
            return_value=[
                {"_id": "2022-09-01T00:00:00", "total": 100},
            ]
        )
        mock_collection.aggregate = MagicMock(return_value=mock_cursor)

        dt_from = datetime.datetime(2022, 9, 1)
        dt_upto = datetime.datetime(2022, 10, 1)

        result = await aggregate_salaries(mock_collection, dt_from, dt_upto, "month")

        assert result["dataset"] == [100, 0]

    def test_group_key_format_validation(self) -> None:
        """Проверка обработки неверного типа группировки."""
        # noinspection PyCallingNonCallable
        with pytest.raises(ValueError):
            get_group_key_format("year")
