"""Unit tests for Chapter 5: Argon2id, JWT rotation/reuse detection, Auth API, RBAC."""

from uuid import uuid4

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
import pytest

from src.application.interfaces.security import AuthenticationError
from src.domain.enums.user_role import UserRole
from src.infrastructure.security.argon2_hasher import Argon2PasswordHasher
from src.infrastructure.security.jwt_provider import JwtTokenProvider
from src.presentation.auth_dependencies import (
    AuthUser,
    InMemoryAuthStore,
    get_auth_store,
    get_password_hasher,
    get_token_provider,
    require_roles,
)
from src.presentation.main import app


def _setup_isolated_auth():
    hasher = Argon2PasswordHasher()
    provider = JwtTokenProvider(secret_key="test-secret-key-at-least-32-bytes!!")
    store = InMemoryAuthStore(hasher=hasher)
    app.dependency_overrides[get_password_hasher] = lambda: hasher
    app.dependency_overrides[get_token_provider] = lambda: provider
    app.dependency_overrides[get_auth_store] = lambda: store
    return hasher, provider, store


def teardown_function() -> None:
    app.dependency_overrides.clear()


def test_argon2_hash_and_verify() -> None:
    hasher = Argon2PasswordHasher()
    hashed = hasher.hash_password("StrongPass@123")

    assert hashed != "StrongPass@123"
    assert hashed.startswith("$argon2id$")
    assert hasher.verify_password("StrongPass@123", hashed) is True
    assert hasher.verify_password("WrongPass@123", hashed) is False
    assert hasher.verify_password("StrongPass@123", "not-a-valid-hash") is False


def test_jwt_rotation_and_reuse_detection() -> None:
    provider = JwtTokenProvider(secret_key="test-secret-key-at-least-32-bytes!!")
    user_id = uuid4()

    refresh_1 = provider.create_refresh_token(user_id, "u@test.local", UserRole.PATIENT)
    access_2, refresh_2, _ = provider.rotate_refresh_token(refresh_1)

    assert provider.decode_token(access_2, expected_type="access")["sub"] == str(user_id)
    assert refresh_2 != refresh_1

    # Reusing refresh_1 must fail AND revoke refresh_2 too.
    with pytest.raises(AuthenticationError):
        provider.rotate_refresh_token(refresh_1)
    with pytest.raises(AuthenticationError):
        provider.rotate_refresh_token(refresh_2)


def test_auth_router_full_flow_register_login_refresh_logout() -> None:
    _setup_isolated_auth()
    client = TestClient(app)

    # Register (201)
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Trần Minh",
            "email": "minh@clinichub.local",
            "password": "Password@123",
            "role": "Patient",
        },
    )
    assert reg.status_code == 201
    assert reg.json()["role"] == "Patient"

    # Duplicate email (409)
    dup = client.post(
        "/api/auth/register",
        json={
            "full_name": "Trần Minh 2",
            "email": "minh@clinichub.local",
            "password": "Password@123",
        },
    )
    assert dup.status_code == 409

    # Wrong password (401)
    bad_login = client.post(
        "/api/auth/login",
        json={"email": "minh@clinichub.local", "password": "wrong"},
    )
    assert bad_login.status_code == 401

    # Login (200)
    login_resp = client.post(
        "/api/auth/login",
        json={"email": "minh@clinichub.local", "password": "Password@123"},
    )
    assert login_resp.status_code == 200
    tokens = login_resp.json()

    # /me without token -> 401, with token -> 200
    assert client.get("/api/auth/me").status_code == 401
    me = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert me.status_code == 200
    assert me.json()["email"] == "minh@clinichub.local"

    # Refresh rotation (200)
    ref = client.post(
        "/api/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert ref.status_code == 200
    new_tokens = ref.json()

    # Reusing old refresh token -> 401
    reused = client.post(
        "/api/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert reused.status_code == 401

    # Login again & logout (200), then refresh must fail (401)
    login2 = client.post(
        "/api/auth/login",
        json={"email": "minh@clinichub.local", "password": "Password@123"},
    ).json()
    logout = client.post(
        "/api/auth/logout",
        json={"refresh_token": login2["refresh_token"]},
    )
    assert logout.status_code == 200
    after_logout = client.post(
        "/api/auth/refresh",
        json={"refresh_token": login2["refresh_token"]},
    )
    assert after_logout.status_code == 401
    assert new_tokens["access_token"] != tokens["access_token"]


def test_rbac_401_vs_403_for_patient_doctor_admin() -> None:
    hasher = Argon2PasswordHasher()
    provider = JwtTokenProvider(secret_key="test-secret-key-at-least-32-bytes!!")
    store = InMemoryAuthStore(hasher=hasher)

    test_app = FastAPI()
    test_app.dependency_overrides[get_password_hasher] = lambda: hasher
    test_app.dependency_overrides[get_token_provider] = lambda: provider
    test_app.dependency_overrides[get_auth_store] = lambda: store

    @test_app.get("/doctor-only")
    async def doctor_only(
        user: AuthUser = Depends(require_roles(UserRole.DOCTOR)),
    ) -> dict[str, str]:
        return {"role": user.role.value}

    @test_app.get("/admin-only")
    async def admin_only(
        user: AuthUser = Depends(require_roles(UserRole.ADMIN)),
    ) -> dict[str, str]:
        return {"role": user.role.value}

    client = TestClient(test_app)

    patient = store.get_by_email("patient@clinichub.local")
    doctor = store.get_by_email("doctor@clinichub.local")
    admin = store.get_by_email("admin@clinichub.local")
    assert patient and doctor and admin

    patient_tok = provider.create_access_token(patient.id, patient.email, patient.role)
    doctor_tok = provider.create_access_token(doctor.id, doctor.email, doctor.role)
    admin_tok = provider.create_access_token(admin.id, admin.email, admin.role)

    # No token -> 401
    assert client.get("/doctor-only").status_code == 401
    assert client.get("/admin-only").status_code == 401

    # Wrong role -> 403
    assert (
        client.get("/doctor-only", headers={"Authorization": f"Bearer {patient_tok}"}).status_code
        == 403
    )
    assert (
        client.get("/admin-only", headers={"Authorization": f"Bearer {doctor_tok}"}).status_code
        == 403
    )

    # Allowed role -> 200
    assert (
        client.get("/doctor-only", headers={"Authorization": f"Bearer {doctor_tok}"}).status_code
        == 200
    )
    assert (
        client.get("/admin-only", headers={"Authorization": f"Bearer {admin_tok}"}).status_code
        == 200
    )
