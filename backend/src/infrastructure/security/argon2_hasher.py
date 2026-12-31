"""Argon2id password hasher implementation using argon2-cffi."""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from src.application.interfaces.security import IPasswordHasher


class Argon2PasswordHasher(IPasswordHasher):
    """Hashes and verifies passwords using the Argon2id algorithm."""

    def __init__(self, hasher: PasswordHasher | None = None) -> None:
        self._hasher = hasher or PasswordHasher()

    def hash_password(self, plain_password: str) -> str:
        if not plain_password:
            raise ValueError("Mật khẩu không được để trống.")
        return self._hasher.hash(plain_password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        try:
            return self._hasher.verify(hashed_password, plain_password)
        except (VerifyMismatchError, InvalidHashError):
            return False
