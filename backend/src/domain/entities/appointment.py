from dataclasses import dataclass, field
from datetime import datetime, date, timezone
from uuid import UUID, uuid4

from src.domain.enums.appointment_status import AppointmentStatus
from src.domain.exceptions.domain_error import (
    InvalidAppointmentStateError,
    InvalidCheckInDateError,
)


@dataclass
class Appointment:
    patient_id: UUID
    time_slot_id: UUID
    appointment_date: date
    qr_token: str
    id: UUID = field(default_factory=uuid4)
    status: AppointmentStatus = AppointmentStatus.CONFIRMED
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @classmethod
    def create(
        cls,
        patient_id: UUID,
        time_slot_id: UUID,
        appointment_date: date,
        qr_token: str,
        id: UUID | None = None,
    ) -> "Appointment":
        return cls(
            id=id if id is not None else uuid4(),
            patient_id=patient_id,
            time_slot_id=time_slot_id,
            appointment_date=appointment_date,
            qr_token=qr_token,
        )

    def cancel(self) -> None:
        if self.status != AppointmentStatus.CONFIRMED:
            raise InvalidAppointmentStateError(
                f"Không thể xác nhận huỷ lịch được {self.status.value}"
            )
        self.status = AppointmentStatus.CANCELLED

    def check_in(self, check_in_date: date) -> None:
        if self.status != AppointmentStatus.CONFIRMED:
            raise InvalidAppointmentStateError(
                f"Không thể xác nhận đăng ký được {self.status.value}"
            )
        if check_in_date != self.appointment_date:
            raise InvalidCheckInDateError(
                f"Không trùng với thời gian đăng ký {self.appointment_date}"
            )
        self.status = AppointmentStatus.CHECKED_IN

    def complete(self) -> None:
        if self.status != AppointmentStatus.CHECKED_IN:
            raise InvalidAppointmentStateError(
                f"Không thể hoàn thành được! {self.status.value}"
            )
        self.status = AppointmentStatus.COMPLETED
