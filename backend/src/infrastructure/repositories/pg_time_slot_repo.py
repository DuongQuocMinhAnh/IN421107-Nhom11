from datetime import date
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.interfaces.repositories import ITimeSlotRepository
from src.domain.entities.time_slot import TimeSlot
from src.infrastructure.database.orm_models import TimeSlotORM


class PgTimeSlotRepository(ITimeSlotRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, time_slot_id: UUID) -> TimeSlot | None:
        row = await self._session.get(TimeSlotORM, time_slot_id)
        return self._to_entity(row) if row else None

    async def list_available_by_doctor(
        self, doctor_id: UUID, slot_date: date
    ) -> list[TimeSlot]:
        stmt = select(TimeSlotORM).where(
            TimeSlotORM.doctor_id == doctor_id,
            TimeSlotORM.slot_date == slot_date,
            TimeSlotORM.is_booked.is_(False),
        )
        rows = (await self._session.execute(stmt)).scalars().all()
        return [self._to_entity(r) for r in rows]

    async def save(self, time_slot: TimeSlot) -> TimeSlot:
        orm = await self._session.get(TimeSlotORM, time_slot.id)
        if orm is None:
            orm = TimeSlotORM(
                id=time_slot.id,
                doctor_id=time_slot.doctor_id,
                slot_date=time_slot.slot_date,
                start_time=time_slot.start_time,
                end_time=time_slot.end_time,
                is_booked=time_slot.is_booked,
            )
            self._session.add(orm)
        else:
            orm.is_booked = time_slot.is_booked
        await self._session.commit()
        return time_slot

    @staticmethod
    def _to_entity(orm: TimeSlotORM) -> TimeSlot:
        return TimeSlot(
            id=orm.id,
            doctor_id=orm.doctor_id,
            slot_date=orm.slot_date,
            start_time=orm.start_time,
            end_time=orm.end_time,
            is_booked=orm.is_booked,
        )