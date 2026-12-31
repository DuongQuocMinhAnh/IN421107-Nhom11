from uuid import UUID

from src.application.dtos.patient_dto import PatientResponse
from src.application.interfaces.repositories import IPatientRepository
from src.domain.exceptions.domain_error import DomainError


class PatientService:
    """Service xử lý nghiệp vụ Bệnh nhân."""

    def __init__(self, patient_repo: IPatientRepository) -> None:
        self._patient_repo = patient_repo

    async def get_patient(self, patient_id: UUID) -> PatientResponse:
        patient = await self._patient_repo.get_by_id(patient_id)
        if patient is None:
            raise DomainError("Không tìm thấy bệnh nhân.", code="PATIENT_NOT_FOUND")
        return PatientResponse.model_validate(patient)

    async def ensure_can_book(self, patient_id: UUID) -> None:
        patient = await self._patient_repo.get_by_id(patient_id)
        if patient is None:
            raise DomainError("Không tìm thấy bệnh nhân.", code="PATIENT_NOT_FOUND")
        patient.ensure_can_book()

    async def unlock_patient(self, patient_id: UUID) -> PatientResponse:
        patient = await self._patient_repo.get_by_id(patient_id)
        if patient is None:
            raise DomainError("Không tìm thấy bệnh nhân.", code="PATIENT_NOT_FOUND")
        patient.unlock_booking()
        await self._patient_repo.save(patient)
        return PatientResponse.model_validate(patient)