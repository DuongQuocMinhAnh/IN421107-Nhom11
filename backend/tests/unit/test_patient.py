"""Unit tests for the Patient domain entity (Arrange - Act - Assert)."""

import pytest

from backend.src.domain.constants import MAX_LATE_CANCELLATIONS
from backend.src.domain.entities.patient import Patient
from backend.src.domain.exceptions.domain_error import (
    DomainError,
    PatientBookingLockedError,
)


def test_create_patient_valid() -> None:
    # Arrange
    full_name = "  Nguyen Van A  "
    email = "  nguyenvana@example.com  "
    phone_number = "  +84901234567  "

    # Act
    patient = Patient.create(
        full_name=full_name,
        email=email,
        phone_number=phone_number,
    )

    # Assert
    assert patient.full_name == "Nguyen Van A"
    assert patient.email == "nguyenvana@example.com"
    assert patient.phone_number == "+84901234567"
    assert patient.late_cancel_count == 0
    assert patient.is_booking_locked is False


@pytest.mark.parametrize(
    ("full_name", "email", "phone_number"),
    [
        ("", "valid@example.com", "0901234567"),
        ("Nguyen Van A", "invalid-email", "0901234567"),
        ("Nguyen Van A", "valid@example.com", "12345"),
    ],
)
def test_create_patient_invalid_raises_domain_error(
    full_name: str,
    email: str,
    phone_number: str,
) -> None:
    # Arrange / Act / Assert
    with pytest.raises(DomainError):
        Patient.create(
            full_name=full_name,
            email=email,
            phone_number=phone_number,
        )


def test_ensure_can_book_succeeds_when_unlocked(sample_patient: Patient) -> None:
    # Arrange / Act / Assert
    assert sample_patient.is_booking_locked is False
    sample_patient.ensure_can_book()


def test_ensure_can_book_raises_when_locked(locked_patient: Patient) -> None:
    # Arrange
    assert locked_patient.is_booking_locked is True

    # Act / Assert
    with pytest.raises(PatientBookingLockedError):
        locked_patient.ensure_can_book()


def test_record_late_cancellation_locks_at_threshold(sample_patient: Patient) -> None:
    # Arrange
    assert sample_patient.late_cancel_count == 0

    # Act: cancel strictly fewer than MAX_LATE_CANCELLATIONS times
    for _ in range(MAX_LATE_CANCELLATIONS - 1):
        sample_patient.record_late_cancellation()

    # Assert: still unlocked before reaching threshold
    assert sample_patient.late_cancel_count == MAX_LATE_CANCELLATIONS - 1
    assert sample_patient.is_booking_locked is False

    # Act: reach threshold
    sample_patient.record_late_cancellation()

    # Assert: automatically locked at MAX_LATE_CANCELLATIONS
    assert sample_patient.late_cancel_count == MAX_LATE_CANCELLATIONS
    assert sample_patient.is_booking_locked is True


def test_unlock_booking_resets_lock_and_counter(locked_patient: Patient) -> None:
    # Arrange
    assert locked_patient.is_booking_locked is True
    assert locked_patient.late_cancel_count == MAX_LATE_CANCELLATIONS

    # Act
    locked_patient.unlock_booking()

    # Assert
    assert locked_patient.is_booking_locked is False
    assert locked_patient.late_cancel_count == 0
    locked_patient.ensure_can_book()
