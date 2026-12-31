from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.interfaces.repositories import IPatientRepository
from src.domain.entities.patient import Patient
from src.infrastructure.database.orm_models import PatientORM


class PgPatientRepository(IPatientRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, patient_id: UUID) -> Patient | None:
        row = await self._session.get(PatientORM, patient_id)
        return self._to_entity(row) if row else None

    async def get_by_email(self, email: str) -> Patient | None:
        stmt = select(PatientORM).where(PatientORM.email == email)
        row = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._to_entity(row) if row else None

    async def save(self, patient: Patient) -> Patient:
        orm = await self._session.get(PatientORM, patient.id)
        if orm is None:
            orm = PatientORM(
                id=patient.id,
                full_name=patient.full_name,
                email=patient.email,
                phone_number=patient.phone_number,
                late_cancel_count=patient.late_cancel_count,
                is_booking_locked=patient.is_booking_locked,
            )
            self._session.add(orm)
        else:
            orm.full_name = patient.full_name
            orm.email = patient.email
            orm.phone_number = patient.phone_number
            orm.late_cancel_count = patient.late_cancel_count
            orm.is_booking_locked = patient.is_booking_locked
        await self._session.commit()
        return patient

    @staticmethod
    def _to_entity(orm: PatientORM) -> Patient:
        return Patient(
            id=orm.id,
            full_name=orm.full_name,
            email=orm.email,
            phone_number=orm.phone_number,
            late_cancel_count=orm.late_cancel_count,
            is_booking_locked=orm.is_booking_locked,
        )