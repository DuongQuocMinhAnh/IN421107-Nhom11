"""Unit tests for Chapter 4: RFC 9457 ProblemDetails, Mapper, Pagination, Logging."""

from datetime import date, datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

from fastapi.testclient import TestClient

from src.domain.constants import MAX_LATE_CANCELLATIONS
from src.domain.entities.appointment import Appointment
from src.domain.enums.appointment_status import AppointmentStatus
from src.infrastructure.logging.logging_config import configure_logging, get_logger
from src.infrastructure.repositories.pg_appointment_repo import AppointmentMapper
from src.presentation.dependencies import (
    DEMO_PATIENT_ID,
    DEMO_SLOT_1_ID,
    DEMO_SLOT_2_ID,
    _InMemoryStore,
    get_in_memory_store,
)
from src.presentation.main import app


def teardown_function() -> None:
    app.dependency_overrides.clear()


def test_problem_details_403_when_patient_booking_locked() -> None:
    store = _InMemoryStore()
    patient = store.patient_repo._items[DEMO_PATIENT_ID]
    for _ in range(MAX_LATE_CANCELLATIONS):
        patient.record_late_cancellation()
    app.dependency_overrides[get_in_memory_store] = lambda: store

    client = TestClient(app)
    resp = client.post(
        "/api/appointments",
        json={
            "patient_id": str(DEMO_PATIENT_ID),
            "time_slot_id": str(DEMO_SLOT_1_ID),
        },
    )

    assert resp.status_code == 403
    assert resp.headers["content-type"].startswith("application/problem+json")
    body = resp.json()
    assert body["status"] == 403
    assert body["code"] == "PATIENT_BOOKING_LOCKED"
    assert "detail" in body and body["detail"]
    assert body["instance"] == "/api/appointments"


def test_problem_details_409_when_slot_already_booked() -> None:
    store = _InMemoryStore()
    app.dependency_overrides[get_in_memory_store] = lambda: store
    client = TestClient(app)

    payload = {
        "patient_id": str(DEMO_PATIENT_ID),
        "time_slot_id": str(DEMO_SLOT_1_ID),
    }
    assert client.post("/api/appointments", json=payload).status_code == 201

    dup = client.post("/api/appointments", json=payload)
    assert dup.status_code == 409
    assert dup.headers["content-type"].startswith("application/problem+json")
    assert dup.json()["code"] == "SLOT_ALREADY_BOOKED"


def test_appointments_pagination_and_status_filter() -> None:
    store = _InMemoryStore()
    app.dependency_overrides[get_in_memory_store] = lambda: store
    client = TestClient(app)

    r1 = client.post(
        "/api/appointments",
        json={
            "patient_id": str(DEMO_PATIENT_ID),
            "time_slot_id": str(DEMO_SLOT_1_ID),
        },
    )
    r2 = client.post(
        "/api/appointments",
        json={
            "patient_id": str(DEMO_PATIENT_ID),
            "time_slot_id": str(DEMO_SLOT_2_ID),
        },
    )
    assert r1.status_code == 201 and r2.status_code == 201

    # Cancel the first appointment
    appt_1_id = r1.json()["id"]
    assert client.post(f"/api/appointments/{appt_1_id}/cancel").status_code == 200

    # Page 1, size 1 -> total 2, total_pages 2
    p1 = client.get("/api/appointments", params={"page": 1, "page_size": 1}).json()
    assert p1["total"] == 2
    assert p1["page"] == 1
    assert p1["page_size"] == 1
    assert p1["total_pages"] == 2
    assert len(p1["items"]) == 1

    # Filter CONFIRMED -> 1 result
    confirmed = client.get(
        "/api/appointments", params={"status": "CONFIRMED"}
    ).json()
    assert confirmed["total"] == 1
    assert confirmed["items"][0]["status"] == "CONFIRMED"


def test_appointment_mapper_round_trip() -> None:
    entity = Appointment.create(
        patient_id=uuid4(),
        time_slot_id=uuid4(),
        appointment_date=date(2026, 12, 31),
        qr_token="QR-MAPPER-TEST",
    )
    orm_obj = SimpleNamespace()
    AppointmentMapper.apply_to_orm(entity, orm_obj)

    # Simulate naive datetime returned from DB
    orm_obj.created_at = datetime(2026, 12, 31, 8, 0, 0)
    mapped_back = AppointmentMapper.to_entity(orm_obj)

    assert mapped_back.id == entity.id
    assert mapped_back.patient_id == entity.patient_id
    assert mapped_back.time_slot_id == entity.time_slot_id
    assert mapped_back.appointment_date == date(2026, 12, 31)
    assert mapped_back.qr_token == "QR-MAPPER-TEST"
    assert mapped_back.status == AppointmentStatus.CONFIRMED
    assert mapped_back.created_at.tzinfo == timezone.utc


def test_configure_logging_structlog_works() -> None:
    configure_logging(level="INFO", json_logs=True)
    log = get_logger("test.ch04")
    log.info("structlog_smoke_test", ok=True)
