from datetime import date
from typing import Any
from uuid import UUID, uuid4

from backend.src.application.interfaces.qr_generator import IQrGenerator


class AppointmentFactory:
    """Factory encapsulating QR token generation and valid Appointment creation."""

    def __init__(self, qr_generator: IQrGenerator) -> None:
        self._qr_generator = qr_generator

    def create_appointment(
        self,
        patient_id: UUID,
        doctor_id: UUID,
        time_slot_id: UUID,
        appointment_date: date,
        appointment_cls: Any = None,
    ) -> Any:
        """Generate a QR token for the appointment and delegate creation to Appointment.create()."""
        appointment_id = uuid4()
        qr_token = self._qr_generator.generate_token(
            appointment_id=appointment_id,
            appointment_date=appointment_date,
        )

        if appointment_cls is None:
            from backend.src.domain.entities.appointment import Appointment

            appointment_cls = Appointment

        return appointment_cls.create(
            id=appointment_id,
            patient_id=patient_id,
            doctor_id=doctor_id,
            time_slot_id=time_slot_id,
            appointment_date=appointment_date,
            qr_token=qr_token,
        )