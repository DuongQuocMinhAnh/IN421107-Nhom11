from dataclasses import dataclass
from datetime import datetime, date
from uuid import UUID, uuid4

from domain.enums.appointment_status import AppointmentStatus
from domain.exceptions import InvalidAppointmentStateError, InvalidCheckInDateError
@dataclass
class Appointment:
    id: UUID
    patient_id: UUID
    time_slot_id: UUID
    appointment_date: date
    qr_token: str
    status: AppointmentStatus
    created_at: datetime

    @classmethod

    def create(cls, patient_id: UUID, time_slot_id: UUID, appointment_date: date):
        return cls(
            id=uuid4(),
            patient_id=patient_id,
            time_slot_id=time_slot_id,
            appointment_date=appointment_date,
            qr_token=uuid4().hex,
            status=AppointmentStatus.CONFIRMED,
            created_at=datetime.now(),
        )

    def cancel(self):
        if self.status != AppointmentStatus.CONFIRMED:
            raise InvalidAppointmentStateError("Chỉ có thể hủy lịch hẹn đang ở trạng thái CONFIRMED.")
        self.status = AppointmentStatus.CANCELLED

    def check_in(self, today: date):
        if self.status != AppointmentStatus.CONFIRMED:
            raise InvalidAppointmentStateError("Chỉ có thể check-in lịch hẹn đang ở trạng thái CONFIRMED.")
        if today != self.appointment_date:
            raise InvalidCheckInDateError("Chỉ được check-in đúng vào ngày khám.")
        self.status = AppointmentStatus.CHECKED_IN

    def complete(self):
        if self.status != AppointmentStatus.CHECKED_IN:
            raise InvalidAppointmentStateError("Chỉ có thể hoàn tất lịch hẹn đã check-in.")
        self.status = AppointmentStatus.COMPLETED