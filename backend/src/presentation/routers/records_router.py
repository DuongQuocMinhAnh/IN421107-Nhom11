from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from src.application.dtos.doctor_record_dto import (
    CreateMedicalRecordRequest,
    MedicalRecordResponse,
)
from src.application.services.record_service import MedicalRecordService
from src.domain.exceptions.domain_error import (
    DomainError,
    EntityNotFoundError,
    InvalidAppointmentStateError,
)
from src.presentation.dependencies import get_medical_record_service

router = APIRouter(prefix="/api/records", tags=["Medical Records"])


@router.post(
    "",
    response_model=MedicalRecordResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_medical_record(
    request: CreateMedicalRecordRequest,
    service: MedicalRecordService = Depends(get_medical_record_service),
) -> MedicalRecordResponse:
    try:
        return await service.create_record(request)
    except EntityNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=exc.message
        ) from exc
    except InvalidAppointmentStateError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=exc.message
        ) from exc
    except DomainError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=exc.message
        ) from exc


@router.get(
    "/by-appointment/{appointment_id}",
    response_model=MedicalRecordResponse,
    status_code=status.HTTP_200_OK,
)
async def get_record_by_appointment(
    appointment_id: UUID,
    service: MedicalRecordService = Depends(get_medical_record_service),
) -> MedicalRecordResponse:
    try:
        return await service.get_by_appointment(appointment_id)
    except EntityNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=exc.message
        ) from exc