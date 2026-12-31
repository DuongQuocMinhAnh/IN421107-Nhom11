from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from src.domain.entities.appointment import Appointment
from src.domain.enums.appointment_status import AppointmentStatus

class CreateAppointmentRequest(BaseModel):
    patient_id: UUID = Field(..., description="ID của bệnh nhân đặt lịch")
    time_slot_id: UUID = Field(..., description="ID của khung giờ khám muốn đặt")


class CancelAppointmentRequest(BaseModel):
    reason: str | None = Field(default=None, max_length=500, description="Lý do hủy lịch")
    cancelled_at: datetime | None = Field(
        default=None,
        description="Thời điểm hủy (mặc định là thời điểm hiện tại theo UTC)",
    )

class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    patient_id: UUID
    time_slot_id: UUID
    appointment_date: date
    qr_token: str
    status: AppointmentStatus
    created_at: datetime

    @classmethod
    def from_entity(cls, appointment: Appointment) -> "AppointmentResponse":
        return cls(
            id=appointment.id,
            patient_id=appointment.patient_id,
            time_slot_id=appointment.time_slot_id,
            appointment_date=appointment.appointment_date,
            qr_token=appointment.qr_token,
            status=appointment.status,
            created_at=appointment.created_at,
        )


class PaginatedAppointmentsResponse(BaseModel):
    """Paginated response wrapper for appointment listings."""

    items: list[AppointmentResponse]
    page: int = Field(..., ge=1)
    page_size: int = Field(..., ge=1, le=100)
    total: int = Field(..., ge=0)
    total_pages: int = Field(..., ge=0)