"""Security service interfaces (Application layer, framework-agnostic)."""

from abc import ABC, abstractmethod
from typing import Any
from uuid import UUID

from src.domain.enums.user_role import UserRole


class AuthenticationError(Exception):
    """Raised when credentials or JWT tokens are missing, invalid, expired, or revoked."""

    def __init__(self, message: str = "Xác thực không hợp lệ.") -> None:
        self.message = message
        super().__init__(message)


class IPasswordHasher(ABC):
    """Abstract interface for password hashing and verification."""

    @abstractmethod
    def hash_password(self, plain_password: str) -> str:
        """Hash a plaintext password."""

    @abstractmethod
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a plaintext password against a stored hash."""


class ITokenProvider(ABC):
    """Abstract interface for issuing, validating, rotating, and revoking JWT tokens."""

    @abstractmethod
    def create_access_token(self, user_id: UUID, email: str, role: UserRole) -> str:
        """Issue a short-lived signed access token."""

    @abstractmethod
    def create_refresh_token(self, user_id: UUID, email: str, role: UserRole) -> str:
        """Issue a longer-lived refresh token tracked for rotation and revocation."""

    @abstractmethod
    def decode_token(self, token: str, expected_type: str = "access") -> dict[str, Any]:
        """Decode and validate a JWT token, checking its expected token type."""

    @abstractmethod
    def rotate_refresh_token(self, refresh_token: str) -> tuple[str, str, dict[str, Any]]:
        """Rotate a valid refresh token and return (new_access, new_refresh, claims)."""

    @abstractmethod
    def revoke_refresh_token(self, refresh_token: str) -> None:
        """Revoke an active refresh token (e.g., on logout)."""
