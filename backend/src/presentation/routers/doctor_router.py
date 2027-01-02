from pydantic import BaseModel, Field

from src.application.dtos.appointment_dto import AppointmentResponse
from src.application.services.checkin_service import CheckInService
from src.presentation.dependencies import get_checkin_service
from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.application.dtos.doctor_record_dto import (
    CreateSlotRequest,
    DoctorResponse,
    TimeSlotResponse,
)
from src.application.services.doctor_service import DoctorService
from src.domain.exceptions.domain_error import DomainError, EntityNotFoundError
from src.presentation.dependencies import get_doctor_service

router = APIRouter(prefix="/api/doctors", tags=["Doctors"])


@router.get("", response_model=list[DoctorResponse], status_code=status.HTTP_200_OK)
async def list_doctors(
    service: DoctorService = Depends(get_doctor_service),
) -> list[DoctorResponse]:
    return await service.list_doctors()


@router.post(
    "/{doctor_id}/slots",
    response_model=TimeSlotResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_slot(
    doctor_id: UUID,
    request: CreateSlotRequest,
    service: DoctorService = Depends(get_doctor_service),
) -> TimeSlotResponse:
    try:
        return await service.create_slot(doctor_id, request)
    except EntityNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=exc.message
        ) from exc
    except DomainError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=exc.message
        ) from exc


@router.get(
    "/{doctor_id}/slots",
    response_model=list[TimeSlotResponse],
    status_code=status.HTTP_200_OK,
)
async def list_available_slots(
    doctor_id: UUID,
    slot_date: date = Query(...),
    service: DoctorService = Depends(get_doctor_service),
) -> list[TimeSlotResponse]:
    return await service.list_available_slots(doctor_id, slot_date)
class QrCheckInRequest(BaseModel):
    qr_token: str = Field(..., min_length=1, description="Chuỗi token mã QR check-in")
    check_in_date: date | None = Field(
        default=None,
        description="Ngày check-in (mặc định là ngày hôm nay)",
    )


@router.post(
    "/check-in",
    response_model=AppointmentResponse,
    status_code=status.HTTP_200_OK,
    summary="Quét mã QR để check-in lịch hẹn",
)
async def check_in_appointment(
    request: QrCheckInRequest,
    service: CheckInService = Depends(get_checkin_service),
) -> AppointmentResponse:
    return await service.check_in_by_qr(
        qr_token=request.qr_token,
        check_in_date=request.check_in_date,
    )