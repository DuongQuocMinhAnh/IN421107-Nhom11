from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.services.patient_service import PatientService
from src.application.services.time_slot_service import TimeSlotService
from src.infrastructure.database.session import get_db_session
from src.infrastructure.repositories.pg_patient_repo import PgPatientRepository
from src.infrastructure.repositories.pg_time_slot_repo import PgTimeSlotRepository


def get_patient_service(
    session: AsyncSession = Depends(get_db_session),
) -> PatientService:
    return PatientService(PgPatientRepository(session))


def get_time_slot_service(
    session: AsyncSession = Depends(get_db_session),
) -> TimeSlotService:
    return TimeSlotService(PgTimeSlotRepository(session))