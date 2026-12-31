from datetime import date, datetime, time
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from src.domain.entities.doctor import Doctor
from src.domain.entities.medical_record import MedicalRecord
from src.domain.entities.time_slot import TimeSlot


class DoctorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    specialty: str
    license_number: str

    @classmethod
    def from_entity(cls, doctor: Doctor) -> "DoctorResponse":
        return cls(
            id=doctor.id,
            full_name=doctor.full_name,
            specialty=doctor.specialty,
            license_number=doctor.license_number,
        )


class CreateSlotRequest(BaseModel):
    slot_date: date = Field(..., description="Ngày khám")
    start_time: time = Field(..., description="Giờ bắt đầu")
    end_time: time = Field(..., description="Giờ kết thúc")


class TimeSlotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    doctor_id: UUID
    slot_date: date
    start_time: time
    end_time: time
    is_booked: bool

    @classmethod
    def from_entity(cls, slot: TimeSlot) -> "TimeSlotResponse":
        return cls(
            id=slot.id,
            doctor_id=slot.doctor_id,
            slot_date=slot.slot_date,
            start_time=slot.start_time,
            end_time=slot.end_time,
            is_booked=slot.is_booked,
        )


class CreateMedicalRecordRequest(BaseModel):
    appointment_id: UUID = Field(..., description="ID lịch hẹn đã CHECKED_IN")
    symptoms: str = Field(default="", max_length=1000)
    diagnosis: str = Field(..., min_length=1, max_length=1000)
    prescription: str = Field(default="", max_length=2000)


class MedicalRecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    appointment_id: UUID
    symptoms: str
    diagnosis: str
    prescription: str
    recorded_at: datetime

    @classmethod
    def from_entity(cls, record: MedicalRecord) -> "MedicalRecordResponse":
        return cls(
            id=record.id,
            appointment_id=record.appointment_id,
            symptoms=record.symptoms,
            diagnosis=record.diagnosis,
            prescription=record.prescription,
            recorded_at=record.recorded_at,
        )