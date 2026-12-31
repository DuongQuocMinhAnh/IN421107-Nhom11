from datetime import date, time
from uuid import UUID
from pydantic import BaseModel, ConfigDict

class CreateTimeSlotRequest(BaseModel):
    doctor_id: UUID
    slot_date: date
    start_time: time
    end_time: time

class TimeSlotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    doctor_id: UUID
    slot_date: date
    start_time: time
    end_time: time
    is_booked: bool