from uuid import UUID
from pydantic import BaseModel, ConfigDict
class PatientResponse(BaseModel):
    model_config = ConfigDict(from_attributes = True)

    id: UUID
    full_name: str
    email: str
    phone_number: str
    late_cancel_count: int
    is_booking_locked: bool
