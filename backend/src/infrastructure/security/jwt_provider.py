"""JWT Access + Refresh Token provider with rotation and reuse detection."""

from datetime import datetime, timedelta, timezone
import os
from typing import Any
from uuid import UUID, uuid4

import jwt

from src.application.interfaces.security import AuthenticationError, ITokenProvider
from src.domain.enums.user_role import UserRole


class JwtTokenProvider(ITokenProvider):
    """Issues HS256 JWT tokens with refresh-token rotation and revocation tracking."""

    def __init__(
        self,
        secret_key: str | None = None,
        algorithm: str | None = None,
        access_token_expire_minutes: int | None = None,
        refresh_token_expire_days: int | None = None,
    ) -> None:
        self._secret_key = secret_key or os.getenv(
            "JWT_SECRET_KEY", "clinichub-dev-secret-key-change-in-production"
        )
        self._algorithm = algorithm or os.getenv("JWT_ALGORITHM", "HS256")
        self.access_token_expire_minutes = access_token_expire_minutes or int(
            os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
        )
        self.refresh_token_expire_days = refresh_token_expire_days or int(
            os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7")
        )
        # Tracks active refresh token JTIs (jti -> user_id) and revoked JTIs for reuse detection.
        self._active_refresh_tokens: dict[str, str] = {}
        self._revoked_refresh_tokens: dict[str, str] = {}

    def _encode_token(
        self,
        *,
        user_id: UUID,
        email: str,
        role: UserRole,
        token_type: str,
        expires_delta: timedelta,
        jti: str | None = None,
    ) -> tuple[str, str]:
        now = datetime.now(timezone.utc)
        token_jti = jti or str(uuid4())
        payload: dict[str, Any] = {
            "sub": str(user_id),
            "email": email,
            "role": role.value,
            "type": token_type,
            "jti": token_jti,
            "iat": now,
            "exp": now + expires_delta,
        }
        encoded = jwt.encode(payload, self._secret_key, algorithm=self._algorithm)
        return encoded, token_jti

    def create_access_token(self, user_id: UUID, email: str, role: UserRole) -> str:
        token, _ = self._encode_token(
            user_id=user_id,
            email=email,
            role=role,
            token_type="access",
            expires_delta=timedelta(minutes=self.access_token_expire_minutes),
        )
        return token

    def create_refresh_token(self, user_id: UUID, email: str, role: UserRole) -> str:
        token, jti = self._encode_token(
            user_id=user_id,
            email=email,
            role=role,
            token_type="refresh",
            expires_delta=timedelta(days=self.refresh_token_expire_days),
        )
        self._active_refresh_tokens[jti] = str(user_id)
        return token

    def decode_token(self, token: str, expected_type: str = "access") -> dict[str, Any]:
        try:
            claims = jwt.decode(
                token,
                self._secret_key,
                algorithms=[self._algorithm],
            )
        except jwt.ExpiredSignatureError as exc:
            raise AuthenticationError("Token đã hết hạn.") from exc
        except jwt.InvalidTokenError as exc:
            raise AuthenticationError("Token không hợp lệ.") from exc

        if claims.get("type") != expected_type:
            raise AuthenticationError(
                f"Loại token không hợp lệ (cần '{expected_type}')."
            )
        return claims

    def _revoke_all_for_user(self, user_id_str: str) -> None:
        to_revoke = [
            jti for jti, uid in self._active_refresh_tokens.items() if uid == user_id_str
        ]
        for jti in to_revoke:
            self._active_refresh_tokens.pop(jti, None)
            self._revoked_refresh_tokens[jti] = user_id_str

    def rotate_refresh_token(
        self, refresh_token: str
    ) -> tuple[str, str, dict[str, Any]]:
        claims = self.decode_token(refresh_token, expected_type="refresh")
        jti = str(claims.get("jti", ""))
        user_id_str = str(claims["sub"])

        if jti in self._revoked_refresh_tokens:
            # Reuse detected: revoke every active refresh token for this user.
            self._revoke_all_for_user(user_id_str)
            raise AuthenticationError(
                "Phát hiện tái sử dụng refresh token đã bị thu hồi. Vui lòng đăng nhập lại."
            )

        if jti not in self._active_refresh_tokens:
            raise AuthenticationError("Refresh token không còn hiệu lực.")

        # Revoke the old token immediately (single-use rotation).
        self._active_refresh_tokens.pop(jti, None)
        self._revoked_refresh_tokens[jti] = user_id_str

        user_id = UUID(user_id_str)
        email = str(claims["email"])
        role = UserRole(claims["role"])

        new_access = self.create_access_token(user_id=user_id, email=email, role=role)
        new_refresh = self.create_refresh_token(user_id=user_id, email=email, role=role)
        return new_access, new_refresh, claims

    def revoke_refresh_token(self, refresh_token: str) -> None:
        claims = self.decode_token(refresh_token, expected_type="refresh")
        jti = str(claims.get("jti", ""))
        user_id_str = str(claims["sub"])
        self._active_refresh_tokens.pop(jti, None)
        self._revoked_refresh_tokens[jti] = user_id_str
