"""Unit tests for Appointment entity and booking rules (Arrange - Act - Assert)."""

from datetime import date, timedelta

import pytest

from backend.src.domain.entities.appointment import Appointment
from backend.src.domain.entities.patient import Patient
from backend.src.domain.entities.time_slot import TimeSlot
from backend.src.domain.enums.appointment_status import AppointmentStatus
from backend.src.domain.exceptions.domain_error import (
    InvalidAppointmentStateError,
    InvalidCheckInDateError,
    PatientBookingLockedError,
    SlotAlreadyBookedError,
)


def test_create_appointment_sets_confirmed_status(
    sample_patient: Patient,
    sample_time_slot: TimeSlot,
) -> None:
    # Arrange
    sample_patient.ensure_can_book()
    sample_time_slot.reserve()

    # Act
    appointment = Appointment.create(
        patient_id=sample_patient.id,
        time_slot_id=sample_time_slot.id,
        appointment_date=sample_time_slot.slot_date,
        qr_token="QR-BOOK-001",
    )

    # Assert
    assert appointment.patient_id == sample_patient.id
    assert appointment.time_slot_id == sample_time_slot.id
    assert appointment.appointment_date == sample_time_slot.slot_date
    assert appointment.qr_token == "QR-BOOK-001"
    assert appointment.status == AppointmentStatus.CONFIRMED
    assert sample_time_slot.is_booked is True


def test_booking_rejected_when_patient_is_locked(
    locked_patient: Patient,
) -> None:
    # Arrange / Act / Assert
    with pytest.raises(PatientBookingLockedError):
        locked_patient.ensure_can_book()


def test_booking_rejected_when_time_slot_already_booked(
    booked_time_slot: TimeSlot,
) -> None:
    # Arrange / Act / Assert
    with pytest.raises(SlotAlreadyBookedError):
        booked_time_slot.reserve()


def test_check_in_on_valid_date_transitions_to_checked_in(
    sample_appointment: Appointment,
) -> None:
    # Arrange
    check_in_date = sample_appointment.appointment_date

    # Act
    sample_appointment.check_in(check_in_date)

    # Assert
    assert sample_appointment.status == AppointmentStatus.CHECKED_IN


def test_check_in_on_wrong_date_raises_invalid_check_in_date_error(
    sample_appointment: Appointment,
) -> None:
    # Arrange
    wrong_date = sample_appointment.appointment_date + timedelta(days=1)

    # Act / Assert
    with pytest.raises(InvalidCheckInDateError):
        sample_appointment.check_in(wrong_date)

    assert sample_appointment.status == AppointmentStatus.CONFIRMED


def test_check_in_when_cancelled_raises_invalid_state_error(
    sample_appointment: Appointment,
) -> None:
    # Arrange
    sample_appointment.cancel()

    # Act / Assert
    with pytest.raises(InvalidAppointmentStateError):
        sample_appointment.check_in(sample_appointment.appointment_date)

    assert sample_appointment.status == AppointmentStatus.CANCELLED


def test_complete_when_checked_in_transitions_to_completed(
    sample_appointment: Appointment,
) -> None:
    # Arrange
    sample_appointment.check_in(sample_appointment.appointment_date)

    # Act
    sample_appointment.complete()

    # Assert
    assert sample_appointment.status == AppointmentStatus.COMPLETED


def test_complete_before_check_in_raises_invalid_state_error(
    sample_appointment: Appointment,
) -> None:
    # Arrange / Act / Assert
    with pytest.raises(InvalidAppointmentStateError):
        sample_appointment.complete()

    assert sample_appointment.status == AppointmentStatus.CONFIRMED


def test_cancel_confirmed_appointment_transitions_to_cancelled(
    sample_appointment: Appointment,
) -> None:
    # Arrange / Act
    sample_appointment.cancel()

    # Assert
    assert sample_appointment.status == AppointmentStatus.CANCELLED


def test_cancel_already_cancelled_appointment_raises_invalid_state_error(
    sample_appointment: Appointment,
) -> None:
    # Arrange
    sample_appointment.cancel()

    # Act / Assert
    with pytest.raises(InvalidAppointmentStateError):
        sample_appointment.cancel()


def test_cancel_after_check_in_raises_invalid_state_error(
    sample_appointment: Appointment,
) -> None:
    # Arrange
    sample_appointment.check_in(date(2026, 12, 15))

    # Act / Assert
    with pytest.raises(InvalidAppointmentStateError):
        sample_appointment.cancel()
