"""Unit tests for BookingService using unittest.mock.AsyncMock (AAA)."""

import asyncio
from datetime import date, datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock
from uuid import UUID, uuid4

import pytest

from src.application.dtos.appointment_dto import (
    CancelAppointmentRequest,
    CreateAppointmentRequest,
)
from src.application.factories.appointment_factory import AppointmentFactory
from src.application.interfaces.qr_generator import IQrGenerator
from src.application.observers.booking_event_dispatcher import BookingEventDispatcher
from src.application.services.booking_service import BookingService
from src.domain.constants import MAX_LATE_CANCELLATIONS
from src.domain.entities.appointment import Appointment
from src.domain.entities.patient import Patient
from src.domain.entities.time_slot import TimeSlot
from src.domain.enums.appointment_status import AppointmentStatus
from src.domain.exceptions.domain_error import (
    EntityNotFoundError,
    PatientBookingLockedError,
    SlotAlreadyBookedError,
)


class _StubQrGenerator(IQrGenerator):
    def generate_token(self, appointment_id: UUID, appointment_date: date) -> str:
        return f"QR-{appointment_id}-{appointment_date.isoformat()}"

    def verify_token(self, token: str, expected_date: date) -> UUID:
        raise NotImplementedError

    def render_qr_image(self, token: str) -> bytes:
        raise NotImplementedError


def _build_service():
    patient_repo = AsyncMock()
    time_slot_repo = AsyncMock()
    appointment_repo = AsyncMock()
    appointment_repo.save.side_effect = lambda appt: appt
    time_slot_repo.save.side_effect = lambda slot: slot
    patient_repo.save.side_effect = lambda patient: patient

    factory = AppointmentFactory(qr_generator=_StubQrGenerator())
    dispatcher = BookingEventDispatcher()
    observer = MagicMock()
    dispatcher.attach(observer)

    service = BookingService(
        patient_repo=patient_repo,
        time_slot_repo=time_slot_repo,
        appointment_repo=appointment_repo,
        appointment_factory=factory,
        event_dispatcher=dispatcher,
    )
    return service, patient_repo, time_slot_repo, appointment_repo, observer


def test_book_appointment_success_reserves_slot_and_emits_event(
    sample_patient: Patient,
    sample_time_slot: TimeSlot,
) -> None:
    # Arrange
    service, patient_repo, time_slot_repo, appointment_repo, observer = _build_service()
    patient_repo.get_by_id.return_value = sample_patient
    time_slot_repo.get_by_id.return_value = sample_time_slot
    request = CreateAppointmentRequest(
        patient_id=sample_patient.id,
        time_slot_id=sample_time_slot.id,
    )

    # Act
    result = asyncio.run(service.book_appointment(request))

    # Assert
    assert result.patient_id == sample_patient.id
    assert result.time_slot_id == sample_time_slot.id
    assert result.status == AppointmentStatus.CONFIRMED
    assert result.qr_token.startswith(f"QR-{result.id}-")
    assert sample_time_slot.is_booked is True
    time_slot_repo.save.assert_awaited_once_with(sample_time_slot)
    appointment_repo.save.assert_awaited_once()
    observer.update.assert_called_once()
    assert observer.update.call_args.args[0] == "APPOINTMENT_BOOKED"


def test_book_appointment_raises_when_patient_not_found(
    sample_time_slot: TimeSlot,
) -> None:
    # Arrange
    service, patient_repo, time_slot_repo, appointment_repo, observer = _build_service()
    patient_repo.get_by_id.return_value = None
    request = CreateAppointmentRequest(
        patient_id=uuid4(),
        time_slot_id=sample_time_slot.id,
    )

    # Act / Assert
    with pytest.raises(EntityNotFoundError):
        asyncio.run(service.book_appointment(request))

    time_slot_repo.get_by_id.assert_not_awaited()
    appointment_repo.save.assert_not_awaited()
    observer.update.assert_not_called()


def test_book_appointment_raises_when_patient_locked(
    locked_patient: Patient,
    sample_time_slot: TimeSlot,
) -> None:
    # Arrange
    service, patient_repo, time_slot_repo, appointment_repo, observer = _build_service()
    patient_repo.get_by_id.return_value = locked_patient
    request = CreateAppointmentRequest(
        patient_id=locked_patient.id,
        time_slot_id=sample_time_slot.id,
    )

    # Act / Assert
    with pytest.raises(PatientBookingLockedError):
        asyncio.run(service.book_appointment(request))

    time_slot_repo.save.assert_not_awaited()
    appointment_repo.save.assert_not_awaited()
    observer.update.assert_not_called()


def test_book_appointment_raises_when_slot_already_booked(
    sample_patient: Patient,
    booked_time_slot: TimeSlot,
) -> None:
    # Arrange
    service, patient_repo, time_slot_repo, appointment_repo, observer = _build_service()
    patient_repo.get_by_id.return_value = sample_patient
    time_slot_repo.get_by_id.return_value = booked_time_slot
    request = CreateAppointmentRequest(
        patient_id=sample_patient.id,
        time_slot_id=booked_time_slot.id,
    )

    # Act / Assert
    with pytest.raises(SlotAlreadyBookedError):
        asyncio.run(service.book_appointment(request))

    appointment_repo.save.assert_not_awaited()
    observer.update.assert_not_called()


def test_cancel_appointment_on_time_releases_slot_without_penalty(
    sample_patient: Patient,
    booked_time_slot: TimeSlot,
    sample_appointment: Appointment,
) -> None:
    # Arrange
    service, patient_repo, time_slot_repo, appointment_repo, observer = _build_service()
    appointment_repo.get_by_id.return_value = sample_appointment
    patient_repo.get_by_id.return_value = sample_patient
    time_slot_repo.get_by_id.return_value = booked_time_slot

    slot_start = datetime.combine(
        booked_time_slot.slot_date,
        booked_time_slot.start_time,
        tzinfo=timezone.utc,
    )
    request = CancelAppointmentRequest(
        reason="Đổi kế hoạch cá nhân",
        cancelled_at=slot_start - timedelta(hours=3),
    )

    # Act
    result = asyncio.run(service.cancel_appointment(sample_appointment.id, request))

    # Assert
    assert result.status == AppointmentStatus.CANCELLED
    assert booked_time_slot.is_booked is False
    assert sample_patient.late_cancel_count == 0
    assert sample_patient.is_booking_locked is False
    patient_repo.save.assert_not_awaited()
    time_slot_repo.save.assert_awaited_once_with(booked_time_slot)
    appointment_repo.save.assert_awaited_once_with(sample_appointment)
    observer.update.assert_called_once()
    assert observer.update.call_args.args[0] == "APPOINTMENT_CANCELLED"
    assert observer.update.call_args.args[1]["is_late_cancel"] is False


def test_cancel_appointment_late_locks_patient_at_threshold(
    sample_patient: Patient,
    booked_time_slot: TimeSlot,
    sample_appointment: Appointment,
) -> None:
    # Arrange
    for _ in range(MAX_LATE_CANCELLATIONS - 1):
        sample_patient.record_late_cancellation()

    service, patient_repo, time_slot_repo, appointment_repo, observer = _build_service()
    appointment_repo.get_by_id.return_value = sample_appointment
    patient_repo.get_by_id.return_value = sample_patient
    time_slot_repo.get_by_id.return_value = booked_time_slot

    slot_start = datetime.combine(
        booked_time_slot.slot_date,
        booked_time_slot.start_time,
        tzinfo=timezone.utc,
    )
    request = CancelAppointmentRequest(
        reason="Kẹt xe",
        cancelled_at=slot_start - timedelta(minutes=30),
    )

    # Act
    result = asyncio.run(service.cancel_appointment(sample_appointment.id, request))

    # Assert
    assert result.status == AppointmentStatus.CANCELLED
    assert booked_time_slot.is_booked is False
    assert sample_patient.late_cancel_count == MAX_LATE_CANCELLATIONS
    assert sample_patient.is_booking_locked is True
    patient_repo.save.assert_awaited_once_with(sample_patient)
    observer.update.assert_called_once()
    assert observer.update.call_args.args[1]["is_late_cancel"] is True
    assert observer.update.call_args.args[1]["is_booking_locked"] is True


def test_get_appointment_not_found_raises() -> None:
    # Arrange
    service, _, _, appointment_repo, _ = _build_service()
    appointment_repo.get_by_id.return_value = None

    # Act / Assert
    with pytest.raises(EntityNotFoundError):
        asyncio.run(service.get_appointment(uuid4()))


def test_list_appointments_filters_by_status(
    sample_patient: Patient,
) -> None:
    # Arrange
    service, _, _, appointment_repo, _ = _build_service()
    confirmed = Appointment.create(
        patient_id=sample_patient.id,
        time_slot_id=uuid4(),
        appointment_date=date(2026, 12, 20),
        qr_token="QR-1",
    )
    cancelled = Appointment.create(
        patient_id=sample_patient.id,
        time_slot_id=uuid4(),
        appointment_date=date(2026, 12, 21),
        qr_token="QR-2",
    )
    cancelled.cancel()
    appointment_repo.list_by_patient.return_value = [confirmed, cancelled]

    # Act
    result = asyncio.run(
        service.list_appointments(
            patient_id=sample_patient.id,
            status=AppointmentStatus.CONFIRMED,
        )
    )

    # Assert
    assert len(result) == 1
    assert result[0].id == confirmed.id
