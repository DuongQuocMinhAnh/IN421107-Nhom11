from datetime import date
from uuid import UUID

from src.application.dtos.time_slot_dto import (
    CreateTimeSlotRequest,
    TimeSlotResponse,
)
from src.application.interfaces.repositories import ITimeSlotRepository
from src.domain.entities.time_slot import TimeSlot


class TimeSlotService:
    """Service xử lý nghiệp vụ Khung giờ khám."""

    def __init__(self, slot_repo: ITimeSlotRepository) -> None:
        self._slot_repo = slot_repo

    async def create_slot(self, request: CreateTimeSlotRequest) -> TimeSlotResponse:
        slot = TimeSlot.create(
            doctor_id=request.doctor_id,
            slot_date=request.slot_date,
            start_time=request.start_time,
            end_time=request.end_time,
        )
        await self._slot_repo.save(slot)
        return TimeSlotResponse.model_validate(slot)

    async def list_available_slots(
        self, doctor_id: UUID, slot_date: date
    ) -> list[TimeSlotResponse]:
        slots = await self._slot_repo.list_available_by_doctor(doctor_id, slot_date)
        return [
            TimeSlotResponse.model_validate(slot)
            for slot in slots
            if not slot.is_booked
        ]