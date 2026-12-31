"""PostgreSQL (SQLAlchemy 2.0 Async) implementation of IDoctorRepository."""

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.interfaces.repositories import IDoctorRepository
from src.domain.entities.doctor import Doctor


class PgDoctorRepository(IDoctorRepository):
    """Async PostgreSQL repository for Doctor entities."""

    def __init__(self, session: AsyncSession, orm_model: type[Any]) -> None:
        self._session = session
        self._orm_model = orm_model

    async def get_by_id(self, doctor_id: UUID) -> Doctor | None:
        row = await self._session.get(self._orm_model, doctor_id)
        return self._to_entity(row) if row is not None else None

    async def list_all(self) -> list[Doctor]:
        stmt = select(self._orm_model).order_by(self._orm_model.full_name.asc())
        rows = (await self._session.execute(stmt)).scalars().all()
        return [self._to_entity(row) for row in rows]

    async def save(self, doctor: Doctor) -> Doctor:
        orm = await self._session.get(self._orm_model, doctor.id)
        if orm is None:
            orm = self._orm_model(
                id=doctor.id,
                full_name=doctor.full_name,
                specialty=doctor.specialty,
                license_number=doctor.license_number,
            )
            self._session.add(orm)
        else:
            orm.full_name = doctor.full_name
            orm.specialty = doctor.specialty
            orm.license_number = doctor.license_number

        await self._session.commit()
        await self._session.refresh(orm)
        return self._to_entity(orm)

    @staticmethod
    def _to_entity(orm: Any) -> Doctor:
        return Doctor(
            id=orm.id,
            full_name=orm.full_name,
            specialty=orm.specialty,
            license_number=orm.license_number,
        )
