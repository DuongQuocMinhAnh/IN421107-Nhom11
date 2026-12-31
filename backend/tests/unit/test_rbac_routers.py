"""RBAC integration tests on patients_router (Admin) and slots_router (Doctor)."""

from datetime import date, timedelta

from fastapi.testclient import TestClient

from src.infrastructure.security.argon2_hasher import Argon2PasswordHasher
from src.infrastructure.security.jwt_provider import JwtTokenProvider
from src.presentation.auth_dependencies import (
    InMemoryAuthStore,
    get_auth_store,
    get_password_hasher,
    get_token_provider,
)
from src.presentation.dependencies import (
    DEMO_DOCTOR_ID,
    DEMO_PATIENT_ID,
    _InMemoryStore,
    get_in_memory_store,
)
from src.presentation.main import app


def _setup():
    hasher = Argon2PasswordHasher()
    provider = JwtTokenProvider(secret_key="test-secret-key-at-least-32-bytes!!")
    auth_store = InMemoryAuthStore(hasher=hasher)
    data_store = _InMemoryStore()

    app.dependency_overrides[get_password_hasher] = lambda: hasher
    app.dependency_overrides[get_token_provider] = lambda: provider
    app.dependency_overrides[get_auth_store] = lambda: auth_store
    app.dependency_overrides[get_in_memory_store] = lambda: data_store

    def token_for(email: str) -> str:
        user = auth_store.get_by_email(email)
        assert user is not None
        return provider.create_access_token(user.id, user.email, user.role)

    return TestClient(app), token_for


def teardown_function() -> None:
    app.dependency_overrides.clear()


def test_unlock_patient_requires_admin_role() -> None:
    client, token_for = _setup()
    url = f"/api/patients/{DEMO_PATIENT_ID}/unlock"

    # Unauthenticated -> 401
    assert client.post(url).status_code == 401

    # Patient & Doctor -> 403 Forbidden
    assert (
        client.post(
            url,
            headers={"Authorization": f"Bearer {token_for('patient@clinichub.local')}"},
        ).status_code
        == 403
    )
    assert (
        client.post(
            url,
            headers={"Authorization": f"Bearer {token_for('doctor@clinichub.local')}"},
        ).status_code
        == 403
    )

    # Admin -> 200 OK
    resp = client.post(
        url,
        headers={"Authorization": f"Bearer {token_for('admin@clinichub.local')}"},
    )
    assert resp.status_code == 200
    assert resp.json()["is_booking_locked"] is False


def test_create_slot_requires_doctor_role() -> None:
    client, token_for = _setup()
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    payload = {
        "doctor_id": str(DEMO_DOCTOR_ID),
        "slot_date": tomorrow,
        "start_time": "10:00:00",
        "end_time": "11:00:00",
    }

    # Unauthenticated -> 401
    assert client.post("/api/slots", json=payload).status_code == 401

    # Patient & Admin -> 403 Forbidden
    assert (
        client.post(
            "/api/slots",
            json=payload,
            headers={"Authorization": f"Bearer {token_for('patient@clinichub.local')}"},
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/slots",
            json=payload,
            headers={"Authorization": f"Bearer {token_for('admin@clinichub.local')}"},
        ).status_code
        == 403
    )

    # Doctor -> 201 Created
    resp = client.post(
        "/api/slots",
        json=payload,
        headers={"Authorization": f"Bearer {token_for('doctor@clinichub.local')}"},
    )
    assert resp.status_code == 201
