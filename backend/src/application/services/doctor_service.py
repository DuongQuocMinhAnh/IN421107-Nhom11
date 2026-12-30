from datetime import date
from uuid import UUID

from src.application.dtos.doctor_record_dto import (
    CreateSlotRequest,
    DoctorResponse,
    TimeSlotResponse,
)
from src.application.interfaces.repositories import (
    IDoctorRepository,
    ITimeSlotRepository,
)
from src.domain.entities.time_slot import TimeSlot
from src.domain.exceptions.domain_error import EntityNotFoundError


class DoctorService:
    def __init__(
        self,
        doctor_repo: IDoctorRepository,
        time_slot_repo: ITimeSlotRepository,
    ) -> None:
        self._doctor_repo = doctor_repo
        self._time_slot_repo = time_slot_repo

    async def list_doctors(self) -> list[DoctorResponse]:
        doctors = await self._doctor_repo.list_all()
        return [DoctorResponse.from_entity(d) for d in doctors]

    async def create_slot(
        self, doctor_id: UUID, request: CreateSlotRequest
    ) -> TimeSlotResponse:
        doctor = await self._doctor_repo.get_by_id(doctor_id)
        if doctor is None:
            raise EntityNotFoundError(f"Không tìm thấy bác sĩ {doctor_id}.")

        slot = TimeSlot.create(
            doctor_id=doctor_id,
            slot_date=request.slot_date,
            start_time=request.start_time,
            end_time=request.end_time,
        )
        saved = await self._time_slot_repo.save(slot)
        return TimeSlotResponse.from_entity(saved)

    async def list_available_slots(
        self, doctor_id: UUID, slot_date: date
    ) -> list[TimeSlotResponse]:
        slots = await self._time_slot_repo.list_available_by_doctor(
            doctor_id=doctor_id, slot_date=slot_date
        )
        return [TimeSlotResponse.from_entity(s) for s in slots]