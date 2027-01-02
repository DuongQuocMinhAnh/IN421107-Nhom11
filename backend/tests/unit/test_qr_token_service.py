from datetime import date
from uuid import uuid4

import pytest

from src.domain.exceptions.domain_error import DomainError
from src.infrastructure.qr.qr_code_generator import QrGeneratorService


def test_empty_secret_key_raises_value_error() -> None:
    with pytest.raises(ValueError):
        QrGeneratorService(secret_key="   ")


def test_verify_token_without_dot_raises_domain_error() -> None:
    service = QrGeneratorService(secret_key="secret-a")
    with pytest.raises(DomainError):
        service.verify_token("invalid-token-format", expected_date=date(2026, 12, 22))


def test_verify_token_with_different_secret_raises_domain_error() -> None:
    signer = QrGeneratorService(secret_key="secret-a")
    verifier = QrGeneratorService(secret_key="secret-b")
    token = signer.generate_token(uuid4(), date(2026, 12, 22))

    with pytest.raises(DomainError):
        verifier.verify_token(token, expected_date=date(2026, 12, 22))


def test_verify_token_with_corrupted_payload_raises_domain_error() -> None:
    service = QrGeneratorService(secret_key="secret-a")
    bad_payload = "bm90LWpzb24"  # base64("not-json")
    sig = service._sign(bad_payload)
    with pytest.raises(DomainError):
        service.verify_token(f"{bad_payload}.{sig}", expected_date=date(2026, 12, 22))