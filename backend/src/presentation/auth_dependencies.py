"""FastAPI authentication & RBAC dependencies (401 Unauthorized vs 403 Forbidden)."""

from dataclasses import dataclass
from functools import lru_cache
from uuid import UUID, uuid4

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.application.interfaces.security import (
    AuthenticationError,
    IPasswordHasher,
    ITokenProvider,
)
from src.domain.enums.user_role import UserRole
from src.infrastructure.security.argon2_hasher import Argon2PasswordHasher
from src.infrastructure.security.jwt_provider import JwtTokenProvider

_bearer_scheme = HTTPBearer(auto_error=False)


@dataclass
class AuthUser:
    id: UUID
    full_name: str
    email: str
    password_hash: str
    role: UserRole


class InMemoryAuthStore:
    """In-memory user store pre-seeded with the 3 demo accounts from README.md."""

    def __init__(self, hasher: IPasswordHasher) -> None:
        self._users_by_email: dict[str, AuthUser] = {}
        self._users_by_id: dict[UUID, AuthUser] = {}

        demo_accounts = [
            ("Nguyễn Văn An", "patient@clinichub.local", "Patient@123", UserRole.PATIENT),
            ("BS. Lê Minh Khoa", "doctor@clinichub.local", "Doctor@123", UserRole.DOCTOR),
            ("Quản trị viên", "admin@clinichub.local", "Admin@123", UserRole.ADMIN),
        ]
        for full_name, email, password, role in demo_accounts:
            self.create_user(
                full_name=full_name,
                email=email,
                password_hash=hasher.hash_password(password),
                role=role,
            )

    def get_by_email(self, email: str) -> AuthUser | None:
        return self._users_by_email.get(email.strip().lower())

    def get_by_id(self, user_id: UUID) -> AuthUser | None:
        return self._users_by_id.get(user_id)

    def create_user(
        self,
        *,
        full_name: str,
        email: str,
        password_hash: str,
        role: UserRole,
    ) -> AuthUser:
        normalized_email = email.strip().lower()
        user = AuthUser(
            id=uuid4(),
            full_name=full_name.strip(),
            email=normalized_email,
            password_hash=password_hash,
            role=role,
        )
        self._users_by_email[normalized_email] = user
        self._users_by_id[user.id] = user
        return user


@lru_cache(maxsize=1)
def get_password_hasher() -> IPasswordHasher:
    return Argon2PasswordHasher()


@lru_cache(maxsize=1)
def get_token_provider() -> JwtTokenProvider:
    return JwtTokenProvider()


@lru_cache(maxsize=1)
def get_auth_store() -> InMemoryAuthStore:
    return InMemoryAuthStore(hasher=get_password_hasher())


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    token_provider: ITokenProvider = Depends(get_token_provider),
    auth_store: InMemoryAuthStore = Depends(get_auth_store),
) -> AuthUser:
    """Validate Bearer JWT access token and return the authenticated user (or 401)."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Thiếu token xác thực (Bearer token).",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        claims = token_provider.decode_token(credentials.credentials, expected_type="access")
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=exc.message,
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    user = auth_store.get_by_id(UUID(str(claims["sub"])))
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Người dùng không còn tồn tại.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_roles(*allowed_roles: UserRole):
    """Dependency factory enforcing RBAC: 401 if unauthenticated, 403 if wrong role."""

    async def _role_checker(
        current_user: AuthUser = Depends(get_current_user),
    ) -> AuthUser:
        if current_user.role not in allowed_roles:
            allowed_names = ", ".join(r.value for r in allowed_roles)
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Không đủ quyền truy cập. Yêu cầu vai trò: {allowed_names}.",
            )
        return current_user

    return _role_checker
