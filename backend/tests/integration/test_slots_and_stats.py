from datetime import date, time
from uuid import UUID, uuid4

import httpx
import pytest
from httpx import ASGITransport

from src.application.services.time_slot_service import TimeSlotService
from src.domain.entities.time_slot import TimeSlot
from src.domain.enums.user_role import UserRole
from src.presentation.auth_dependencies import AuthUser, get_current_user
from src.presentation.dependencies import get_statistics_query, get_time_slot_service
from src.presentation.main import app


class FakeTimeSlotRepo:
    def __init__(self) -> None:
        self._slots: dict[UUID, TimeSlot] = {}

    async def get_by_id(self, time_slot_id: UUID) -> TimeSlot | None:
        return self._slots.get(time_slot_id)

    async def list_available_by_doctor(
        self, doctor_id: UUID, slot_date: date
    ) -> list[TimeSlot]:
        return [
            s
            for s in self._slots.values()
            if s.doctor_id == doctor_id and s.slot_date == slot_date and not s.is_booked
        ]

    async def save(self, time_slot: TimeSlot) -> TimeSlot:
        self._slots[time_slot.id] = time_slot
        return time_slot


class FakeStatisticsQuery:
    async def get_specialty_summary(self, start_date: date, end_date: date) -> list[dict]:
        return [{"specialty": "Nội khoa", "total_appointments": 5}]

    async def get_slot_fill_rate(self, target_date: date) -> float:
        return 0.75


@pytest.fixture
def override_deps():
    fake_repo = FakeTimeSlotRepo()
    fake_stats = FakeStatisticsQuery()
    doctor_user = AuthUser(
        id=uuid4(),
        full_name="BS. Lê Minh Khoa",
        email="doctor@clinichub.local",
        password_hash="hashed",
        role=UserRole.DOCTOR,
    )

    app.dependency_overrides[get_time_slot_service] = lambda: TimeSlotService(fake_repo)
    app.dependency_overrides[get_statistics_query] = lambda: fake_stats
    app.dependency_overrides[get_current_user] = lambda: doctor_user
    yield
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_create_and_list_available_slots(override_deps):
    doctor_id = str(uuid4())
    payload = {
        "doctor_id": doctor_id,
        "slot_date": "2026-12-31",
        "start_time": "09:00:00",
        "end_time": "09:30:00",
    }

    async with httpx.AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        create_resp = await client.post("/api/slots", json=payload)
        assert create_resp.status_code == 201
        assert create_resp.json()["doctor_id"] == doctor_id

        list_resp = await client.get(
            "/api/slots/available",
            params={"doctor_id": doctor_id, "slot_date": "2026-12-31"},
        )
        assert list_resp.status_code == 200
        assert len(list_resp.json()) == 1


@pytest.mark.asyncio
async def test_create_slot_invalid_time_returns_400(override_deps):
    payload = {
        "doctor_id": str(uuid4()),
        "slot_date": "2026-12-31",
        "start_time": "10:00:00",
        "end_time": "09:00:00",
    }

    async with httpx.AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.post("/api/slots", json=payload)
        assert resp.status_code == 400


@pytest.mark.asyncio
async def test_statistics_endpoints(override_deps):
    async with httpx.AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.get(
            "/api/statistics/specialties",
            params={"start_date": "2026-12-01", "end_date": "2026-12-31"},
        )
        assert resp.status_code == 200
        assert resp.json()[0]["specialty"] == "Nội khoa"

        bad_resp = await client.get(
            "/api/statistics/specialties",
            params={"start_date": "2026-12-31", "end_date": "2026-12-01"},
        )
        assert bad_resp.status_code == 400

        rate_resp = await client.get(
            "/api/statistics/slot-fill-rate",
            params={"target_date": "2026-12-31"},
        )
        assert rate_resp.status_code == 200
        assert rate_resp.json()["fill_rate"] == 0.75