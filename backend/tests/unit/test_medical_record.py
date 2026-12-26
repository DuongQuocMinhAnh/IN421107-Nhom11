from uuid import UUID, uuid4

import pytest

from backend.src.domain.entities.medical_record import MedicalRecord
from backend.src.domain.enums.appointment_status import AppointmentStatus
from backend.src.domain.exceptions.domain_error import (
    DomainError,
    InvalidAppointmentStateError,
)


class _StubAppointment:
    """Lightweight stub simulating an Appointment for isolated unit testing."""

    def __init__(self, status: AppointmentStatus) -> None:
        self.id: UUID = uuid4()
        self._status = status

    @property
    def status(self) -> AppointmentStatus:
        return self._status

    def complete(self) -> None:
        self._status = AppointmentStatus.COMPLETED


def test_create_medical_record_success_and_completes_appointment() -> None:
    # Arrange
    appointment = _StubAppointment(status=AppointmentStatus.CHECKED_IN)
    symptoms = "Sốt nhẹ, ho khan"
    diagnosis = "Viêm họng cấp"
    prescription = "Paracetamol 500mg"

    # Act
    record = MedicalRecord.create(
        appointment=appointment,
        symptoms=symptoms,
        diagnosis=diagnosis,
        prescription=prescription,
    )

    # Assert
    assert record.id is not None
    assert record.appointment_id == appointment.id
    assert record.diagnosis == "Viêm họng cấp"
    assert record.recorded_at is not None
    assert appointment.status == AppointmentStatus.COMPLETED


@pytest.mark.parametrize(
    "invalid_status",
    [
        AppointmentStatus.CONFIRMED,
        AppointmentStatus.COMPLETED,
        AppointmentStatus.CANCELLED,
    ],
)
def test_create_medical_record_raises_when_not_checked_in(
    invalid_status: AppointmentStatus,
) -> None:
    # Arrange
    appointment = _StubAppointment(status=invalid_status)

    # Act & Assert
    with pytest.raises(InvalidAppointmentStateError):
        MedicalRecord.create(
            appointment=appointment,
            symptoms="Đau đầu",
            diagnosis="Cảm cúm",
            prescription="Vitamin C",
        )
    assert appointment.status == invalid_status


@pytest.mark.parametrize("empty_diagnosis", ["", "   "])
def test_create_medical_record_raises_when_diagnosis_empty(
    empty_diagnosis: str,
) -> None:
    # Arrange
    appointment = _StubAppointment(status=AppointmentStatus.CHECKED_IN)

    # Act & Assert
    with pytest.raises(DomainError):
        MedicalRecord.create(
            appointment=appointment,
            symptoms="Đau đầu",
            diagnosis=empty_diagnosis,
            prescription="Nghỉ ngơi",
        )
    assert appointment.status == AppointmentStatus.CHECKED_IN