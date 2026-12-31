"""FastAPI router for patient retrieval and admin unlock endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from src.application.dtos.patient_dto import PatientResponse
from src.application.services.patient_service import PatientService
from src.domain.exceptions.domain_error import DomainError
from src.presentation.dependencies import get_patient_service

router = APIRouter(prefix="/api/patients", tags=["Patients"])


@router.get(
    "/{patient_id}",
    response_model=PatientResponse,
    status_code=status.HTTP_200_OK,
    summary="Xem thông tin bệnh nhân",
)
async def get_patient(
    patient_id: UUID,
    service: PatientService = Depends(get_patient_service),
) -> PatientResponse:
    try:
        return await service.get_patient(patient_id)
    except DomainError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=exc.message,
        ) from exc


@router.post(
    "/{patient_id}/unlock",
    response_model=PatientResponse,
    status_code=status.HTTP_200_OK,
    summary="Mở khóa quyền đặt lịch cho bệnh nhân",
)
async def unlock_patient(
    patient_id: UUID,
    service: PatientService = Depends(get_patient_service),
) -> PatientResponse:
    try:
        return await service.unlock_patient(patient_id)
    except DomainError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=exc.message,
        ) from exc
