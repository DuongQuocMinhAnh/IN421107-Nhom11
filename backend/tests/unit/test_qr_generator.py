from datetime import date, timedelta
from uuid import uuid4

import pytest

from src.domain.exceptions.domain_error import (
    DomainError,
    InvalidCheckInDateError,
)
from src.infrastructure.qr.qr_code_generator import QrGeneratorService


def test_generate_and_verify_valid_token() -> None:
    service = QrGeneratorService(secret_key="test-secret-key")
    appt_id = uuid4()
    appt_date = date(2026, 12, 22)

    token = service.generate_token(appt_id, appt_date)
    verified_id = service.verify_token(token, expected_date=appt_date)

    assert verified_id == appt_id


def test_verify_wrong_date_raises_error() -> None:
    service = QrGeneratorService(secret_key="test-secret-key")
    appt_id = uuid4()
    appt_date = date(2026, 12, 22)

    token = service.generate_token(appt_id, appt_date)

    with pytest.raises(InvalidCheckInDateError):
        service.verify_token(token, expected_date=appt_date + timedelta(days=1))


def test_verify_tampered_token_raises_error() -> None:
    service = QrGeneratorService(secret_key="test-secret-key")
    appt_id = uuid4()
    appt_date = date(2026, 12, 22)

    token = service.generate_token(appt_id, appt_date)
    tampered = token[:-1] + ("A" if token[-1] != "A" else "B")

    with pytest.raises(DomainError):
        service.verify_token(tampered, expected_date=appt_date)


def test_render_qr_image_returns_png_bytes() -> None:
    service = QrGeneratorService(secret_key="test-secret-key")
    token = service.generate_token(uuid4(), date(2026, 12, 22))

    image_bytes = service.render_qr_image(token)

    # PNG magic bytes
    assert image_bytes.startswith(b"\x89PNG\r\n\x1a\n")
    assert len(image_bytes) > 100