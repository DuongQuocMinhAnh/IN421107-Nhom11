"""PostgreSQL (SQLAlchemy 2.0 Async) implementation of IMedicalRecordRepository."""

from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.interfaces.repositories import IMedicalRecordRepository
from src.domain.entities.medical_record import MedicalRecord


class PgMedicalRecordRepository(IMedicalRecordRepository):
    """Async PostgreSQL repository for MedicalRecord entities."""

    def __init__(self, session: AsyncSession, orm_model: type[Any]) -> None:
        self._session = session
        self._orm_model = orm_model

    async def get_by_id(self, record_id: UUID) -> MedicalRecord | None:
        row = await self._session.get(self._orm_model, record_id)
        return self._to_entity(row) if row is not None else None

    async def get_by_appointment_id(
        self, appointment_id: UUID
    ) -> MedicalRecord | None:
        stmt = select(self._orm_model).where(
            self._orm_model.appointment_id == appointment_id
        )
        row = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._to_entity(row) if row is not None else None

    async def save(self, medical_record: MedicalRecord) -> MedicalRecord:
        orm = await self._session.get(self._orm_model, medical_record.id)
        if orm is None:
            orm = self._orm_model(
                id=medical_record.id,
                appointment_id=medical_record.appointment_id,
                symptoms=medical_record.symptoms,
                diagnosis=medical_record.diagnosis,
                prescription=medical_record.prescription,
                recorded_at=medical_record.recorded_at,
            )
            self._session.add(orm)
        else:
            orm.symptoms = medical_record.symptoms
            orm.diagnosis = medical_record.diagnosis
            orm.prescription = medical_record.prescription
            orm.recorded_at = medical_record.recorded_at

        await self._session.commit()
        await self._session.refresh(orm)
        return self._to_entity(orm)

    @staticmethod
    def _to_entity(orm: Any) -> MedicalRecord:
        recorded_at = orm.recorded_at
        if isinstance(recorded_at, datetime) and recorded_at.tzinfo is None:
            recorded_at = recorded_at.replace(tzinfo=timezone.utc)

        return MedicalRecord(
            id=orm.id,
            appointment_id=orm.appointment_id,
            symptoms=orm.symptoms,
            diagnosis=orm.diagnosis,
            prescription=orm.prescription,
            recorded_at=recorded_at,
        )
