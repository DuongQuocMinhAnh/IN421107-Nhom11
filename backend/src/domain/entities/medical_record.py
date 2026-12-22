from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Protocol
from uuid import UUID, uuid4

from backend.src.domain.enums.appointment_status import AppointmentStatus
from backend.src.domain.exceptions.domain_error import (
    DomainError,
    InvalidAppointmentStateError,
)


class _CompletableAppointment(Protocol):
    id: UUID

    @property
    def status(self) -> AppointmentStatus: ...

    def complete(self) -> None: ...


@dataclass
class MedicalRecord:
    """Domain entity representing a patient's medical record for an appointment."""

    id: UUID
    appointment_id: UUID
    symptoms: str
    diagnosis: str
    prescription: str
    recorded_at: datetime

    @classmethod
    def create(
        cls,
        appointment: _CompletableAppointment,
        symptoms: str,
        diagnosis: str,
        prescription: str,
    ) -> "MedicalRecord":
        """Create a medical record only when the appointment is CHECKED_IN, then complete it."""
        if appointment.status != AppointmentStatus.CHECKED_IN:
            raise InvalidAppointmentStateError(
                "MedicalRecord can only be created when appointment status is CHECKED_IN."
            )
        if not diagnosis or not diagnosis.strip():
            raise DomainError("MedicalRecord diagnosis must not be empty.")

        appointment.complete()

        return cls(
            id=uuid4(),
            appointment_id=appointment.id,
            symptoms=symptoms.strip() if symptoms else "",
            diagnosis=diagnosis.strip(),
            prescription=prescription.strip() if prescription else "",
            recorded_at=datetime.now(timezone.utc),
        )
