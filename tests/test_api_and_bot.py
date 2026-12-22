"""Тесты FastAPI эндпоинтов, подключения к БД и обработчиков Telegram-бота."""

import json
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient
import pytest
from app.bot import cmd_start, handle_json
from app.db import get_client, get_database
from app.main import app

client = TestClient(app)


class TestFastAPI:
    """Тесты REST API (/aggregate)."""

    @patch("app.main.aggregate_salaries", new_callable=AsyncMock)
    @patch("app.main.get_database")
    def test_aggregate_endpoint_success(self, mock_get_db: MagicMock, mock_agg: AsyncMock) -> None:
        mock_agg.return_value = {
            "dataset": list((5906586, 5515874)),
            "labels": ["2022-09-01T00:00:00", "2022-10-01T00:00:00"],
        }
        response = client.post(
            "/aggregate",
            json={
                "dt_from": "2022-09-01T00:00:00",
                "dt_upto": "2022-10-31T23:59:00",
                "group_type": "month",
            },
        )
        assert response.status_code == 200
        assert response.json()["dataset"] == list((5906586, 5515874))

    def test_aggregate_endpoint_invalid_date(self) -> None:
        response = client.post(
            "/aggregate",
            json={
                "dt_from": "not-a-date",
                "dt_upto": "2022-12-31T23:59:00",
                "group_type": "month",
            },
        )
        assert response.status_code == 400

    def test_aggregate_endpoint_invalid_range(self) -> None:
        response = client.post(
            "/aggregate",
            json={
                "dt_from": "2022-12-31T00:00:00",
                "dt_upto": "2022-09-01T00:00:00",
                "group_type": "month",
            },
        )
        assert response.status_code == 400

    def test_aggregate_endpoint_invalid_group_type(self) -> None:
        response = client.post(
            "/aggregate",
            json={
                "dt_from": "2022-09-01T00:00:00",
                "dt_upto": "2022-12-31T23:59:00",
                "group_type": "year",
            },
        )
        assert response.status_code == 422


class TestTelegramBot:
    """Тесты обработчиков Telegram-бота."""

    @pytest.mark.asyncio
    async def test_cmd_start(self) -> None:
        message = MagicMock()
        message.answer = AsyncMock()

        await cmd_start(message)
        message.answer.assert_called_once()
        assert "JSON" in message.answer.call_args[0][0]

    @pytest.mark.asyncio
    @patch("app.bot.aggregate_salaries", new_callable=AsyncMock)
    @patch("app.bot.get_database")
    async def test_handle_json_success(self, mock_get_db: MagicMock, mock_agg: AsyncMock) -> None:
        expected = {"dataset": list((5906586,)), "labels": ["2022-09-01T00:00:00"]}
        mock_agg.return_value = expected

        message = MagicMock()
        message.text = json.dumps(
            {
                "dt_from": "2022-09-01T00:00:00",
                "dt_upto": "2022-09-30T23:59:00",
                "group_type": "month",
            }
        )
        message.from_user.id = 12345
        message.answer = AsyncMock()

        await handle_json(message)
        message.answer.assert_called_once_with(json.dumps(expected))

    @pytest.mark.asyncio
    async def test_handle_json_invalid_input(self) -> None:
        message = MagicMock()
        message.text = "invalid json"
        message.from_user.id = 12345
        message.answer = AsyncMock()

        await handle_json(message)
        message.answer.assert_called_once()
        assert "Ошибка" in message.answer.call_args[0][0]

    @pytest.mark.asyncio
    async def test_handle_empty_text(self) -> None:
        message = MagicMock()
        message.text = None
        message.answer = AsyncMock()

        await handle_json(message)
        message.answer.assert_called_once()


class TestDatabase:
    """Тесты инициализации клиента MongoDB."""

    @patch("app.db.AsyncIOMotorClient")
    def test_get_client_and_db(self, mock_motor: MagicMock) -> None:
        client_instance = get_client()
        db_instance = get_database()
        assert client_instance is not None
        assert db_instance is not None

