"""Smoke tests for FastAPI appointment endpoints and Swagger /docs."""

from uuid import uuid4

from fastapi.testclient import TestClient

from src.presentation.dependencies import (
    DEMO_PATIENT_ID,
    DEMO_SLOT_1_ID,
    _InMemoryStore,
    get_in_memory_store,
)
from src.presentation.main import app


def _create_isolated_client() -> TestClient:
    fresh_store = _InMemoryStore()
    app.dependency_overrides[get_in_memory_store] = lambda: fresh_store
    return TestClient(app)


def teardown_function() -> None:
    app.dependency_overrides.clear()


def test_health_and_swagger_docs() -> None:
    client = _create_isolated_client()

    health = client.get("/health")
    docs = client.get("/docs")

    assert health.status_code == 200
    assert health.json() == {"status": "ok"}
    assert docs.status_code == 200


def test_create_get_list_cancel_appointment_flow() -> None:
    client = _create_isolated_client()

    # 1. Book appointment (201 Created)
    create_resp = client.post(
        "/api/appointments",
        json={
            "patient_id": str(DEMO_PATIENT_ID),
            "time_slot_id": str(DEMO_SLOT_1_ID),
        },
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    appointment_id = created["id"]
    assert created["status"] == "CONFIRMED"

    # 2. Double booking same slot returns 409 Conflict
    dup_resp = client.post(
        "/api/appointments",
        json={
            "patient_id": str(DEMO_PATIENT_ID),
            "time_slot_id": str(DEMO_SLOT_1_ID),
        },
    )
    assert dup_resp.status_code == 409

    # 3. Get appointment details (200 OK)
    get_resp = client.get(f"/api/appointments/{appointment_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == appointment_id

    # 4. List appointments for patient (200 OK, paginated)
    list_resp = client.get(
        "/api/appointments", params={"patient_id": str(DEMO_PATIENT_ID)}
    )
    assert list_resp.status_code == 200
    list_body = list_resp.json()
    assert list_body["total"] == 1
    assert list_body["page"] == 1
    assert list_body["page_size"] == 20
    assert list_body["total_pages"] == 1
    assert len(list_body["items"]) == 1

    # 5. Cancel appointment (200 OK)
    cancel_resp = client.post(
        f"/api/appointments/{appointment_id}/cancel",
        json={"reason": "Bận đột xuất"},
    )
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()["status"] == "CANCELLED"

    # 6. Non-existent appointment returns 404 Not Found with RFC 9457 ProblemDetails
    missing_resp = client.get(f"/api/appointments/{uuid4()}")
    assert missing_resp.status_code == 404
    assert missing_resp.headers["content-type"].startswith("application/problem+json")
    assert missing_resp.json()["code"] == "ENTITY_NOT_FOUND"
