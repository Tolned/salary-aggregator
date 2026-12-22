"""Тесты логики агрегации данных и генерации временных меток."""

import datetime
from unittest.mock import AsyncMock, MagicMock
import pytest
from app.aggregation import aggregate_salaries, generate_labels, get_group_key_format


class TestGenerateLabels:
    """Тесты для функции generate_labels."""

    def test_hourly_labels(self) -> None:
        start = datetime.datetime(2022, 2, 1, 0, 0, 0)
        end = datetime.datetime(2022, 2, 2, 0, 0, 0)
        labels = generate_labels(start, end, "hour")

        assert len(labels) == 25
        assert labels[0] == "2022-02-01T00:00:00"
        assert labels[-1] == "2022-02-02T00:00:00"

    def test_daily_labels(self) -> None:
        start = datetime.datetime(2022, 10, 1, 0, 0, 0)
        end = datetime.datetime(2022, 11, 30, 23, 59, 0)
        labels = generate_labels(start, end, "day")

        assert len(labels) == 61
        assert labels[0] == "2022-10-01T00:00:00"
        assert labels[-1] == "2022-11-30T00:00:00"

    def test_monthly_labels_cross_year(self) -> None:
        start = datetime.datetime(2022, 9, 1, 0, 0, 0)
        end = datetime.datetime(2023, 1, 31, 23, 59, 0)
        labels = generate_labels(start, end, "month")

        assert labels == [
            "2022-09-01T00:00:00",
            "2022-10-01T00:00:00",
            "2022-11-01T00:00:00",
            "2022-12-01T00:00:00",
            "2023-01-01T00:00:00",
        ]

    def test_invalid_group_type(self) -> None:
        with pytest.raises(ValueError):
            generate_labels(datetime.datetime(2022, 1, 1), datetime.datetime(2022, 1, 2), "year")

        with pytest.raises(ValueError):
            get_group_key_format("week")


class TestAggregateSalaries:
    """Тесты для функции aggregate_salaries."""

    @pytest.mark.asyncio
    async def test_aggregation_example_1_months(self) -> None:
        """Проверка на контрольном примере №1 из ТЗ (по месяцам)."""
        mock_collection = MagicMock()
        mock_cursor = AsyncMock()
        mock_cursor.to_list = AsyncMock(
            return_value=[
                {"_id": "2022-09-01T00:00:00", "total": 5906586},
                {"_id": "2022-10-01T00:00:00", "total": 5515874},
                {"_id": "2022-11-01T00:00:00", "total": 5889803},
                {"_id": "2022-12-01T00:00:00", "total": 6092634},
            ]
        )
        mock_collection.aggregate = MagicMock(return_value=mock_cursor)

        dt_from = datetime.datetime.fromisoformat("2022-09-01T00:00:00")
        dt_upto = datetime.datetime.fromisoformat("2022-12-31T23:59:00")

        result = await aggregate_salaries(mock_collection, dt_from, dt_upto, "month")

        assert result == {
            "dataset": list((5906586, 5515874, 5889803, 6092634)),
            "labels": [
                "2022-09-01T00:00:00",
                "2022-10-01T00:00:00",
                "2022-11-01T00:00:00",
                "2022-12-01T00:00:00",
            ],
        }

    @pytest.mark.asyncio
    async def test_aggregation_with_zeros(self) -> None:
        """Проверка заполнения нулями отсутствующих периодов (как в примере №2 и №3)."""
        mock_collection = MagicMock()
        mock_cursor = AsyncMock()
        mock_cursor.to_list = AsyncMock(
            return_value=[
                {"_id": "2022-10-04T00:00:00", "total": 195028},
            ]
        )
        mock_collection.aggregate = MagicMock(return_value=mock_cursor)

        dt_from = datetime.datetime.fromisoformat("2022-10-01T00:00:00")
        dt_upto = datetime.datetime.fromisoformat("2022-10-04T23:59:00")

        result = await aggregate_salaries(mock_collection, dt_from, dt_upto, "day")

        assert result["dataset"] == [0, 0, 0, 195028]
        assert len(result["labels"]) == 4

