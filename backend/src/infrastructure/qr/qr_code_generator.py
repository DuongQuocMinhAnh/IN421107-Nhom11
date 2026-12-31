import base64
import hashlib
import hmac
import io
import json
from datetime import date
from uuid import UUID

import qrcode

from src.application.interfaces.qr_generator import IQrGenerator
from src.domain.exceptions.domain_error import (
    DomainError,
    InvalidCheckInDateError,
)


class QrGeneratorService(IQrGenerator):
    """Generate, verify (HMAC-SHA256), and render signed appointment QR codes."""

    def __init__(self, secret_key: str) -> None:
        if not secret_key or not secret_key.strip():
            raise ValueError("secret_key must not be empty.")
        self._secret_key = secret_key.encode("utf-8")

    def _sign(self, payload_b64: str) -> str:
        digest = hmac.new(
            self._secret_key,
            payload_b64.encode("utf-8"),
            hashlib.sha256,
        ).digest()
        return base64.urlsafe_b64encode(digest).decode("utf-8").rstrip("=")

    def generate_token(self, appointment_id: UUID, appointment_date: date) -> str:
        payload = {
            "appointment_id": str(appointment_id),
            "appointment_date": appointment_date.isoformat(),
        }
        raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
        payload_b64 = base64.urlsafe_b64encode(raw).decode("utf-8").rstrip("=")
        signature = self._sign(payload_b64)
        return f"{payload_b64}.{signature}"

    def verify_token(self, token: str, expected_date: date) -> UUID:
        try:
            payload_b64, signature = token.split(".", 1)
        except ValueError as exc:
            raise DomainError("Mã QR không đúng định dạng.") from exc

        expected_sig = self._sign(payload_b64)
        if not hmac.compare_digest(signature, expected_sig):
            raise DomainError("Chữ ký mã QR không hợp lệ.")

        padded = payload_b64 + "=" * (-len(payload_b64) % 4)
        try:
            data = json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
            qr_date = date.fromisoformat(data["appointment_date"])
            appointment_id = UUID(data["appointment_id"])
        except (ValueError, KeyError, json.JSONDecodeError) as exc:
            raise DomainError("Nội dung mã QR không hợp lệ.") from exc

        if qr_date != expected_date:
            raise InvalidCheckInDateError(
                f"Mã QR chỉ hợp lệ vào ngày {qr_date.isoformat()}."
            )
        return appointment_id

    def render_qr_image(self, token: str) -> bytes:
        img = qrcode.make(token)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()