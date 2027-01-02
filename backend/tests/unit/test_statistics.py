from datetime import date

import httpx
import pytest
from httpx import ASGITransport

from src.presentation.dependencies import get_statistics_query
from src.presentation.main import app


class _FakeStatisticsQuery:
    async def get_specialty_summary(self, start_date: date, end_date: date) -> list[dict]:
        return [
            {
                "specialty": "Nội tổng quát",
                "total_appointments": 10,
                "completed_count": 7,
                "cancelled_count": 2,
                "cancel_rate": 0.2,
            }
        ]

    async def get_slot_fill_rate(self, target_date: date) -> float:
        return 0.75


@pytest.mark.asyncio
async def test_get_specialty_statistics_ok() -> None:
    app.dependency_overrides[get_statistics_query] = lambda: _FakeStatisticsQuery()
    try:
        async with httpx.AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get(
                "/api/statistics/specialties",
                params={"start_date": "2026-12-01", "end_date": "2026-12-31"},
            )
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["specialty"] == "Nội tổng quát"
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_get_specialty_statistics_invalid_range_returns_400() -> None:
    app.dependency_overrides[get_statistics_query] = lambda: _FakeStatisticsQuery()
    try:
        async with httpx.AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get(
                "/api/statistics/specialties",
                params={"start_date": "2026-12-31", "end_date": "2026-12-01"},
            )
        assert resp.status_code == 400
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_get_slot_fill_rate_ok() -> None:
    app.dependency_overrides[get_statistics_query] = lambda: _FakeStatisticsQuery()
    try:
        async with httpx.AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get(
                "/api/statistics/slot-fill-rate",
                params={"target_date": "2026-12-25"},
            )
        assert resp.status_code == 200
        assert resp.json() == {"target_date": "2026-12-25", "fill_rate": 0.75}
    finally:
        app.dependency_overrides.clear()