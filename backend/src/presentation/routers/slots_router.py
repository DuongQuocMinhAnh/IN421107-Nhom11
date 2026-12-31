"""FastAPI router for Doctor-only time-slot creation and availability lookup."""

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.application.dtos.time_slot_dto import (
    CreateTimeSlotRequest,
    TimeSlotResponse,
)
from src.application.services.time_slot_service import TimeSlotService
from src.domain.enums.user_role import UserRole
from src.domain.exceptions.domain_error import DomainError
from src.presentation.auth_dependencies import AuthUser, require_roles
from src.presentation.dependencies import get_time_slot_service

router = APIRouter(prefix="/api/slots", tags=["TimeSlots"])


@router.post(
    "",
    response_model=TimeSlotResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Mở khung giờ khám mới (chỉ Doctor)",
)
async def create_slot(
    request: CreateTimeSlotRequest,
    service: TimeSlotService = Depends(get_time_slot_service),
    _current_user: AuthUser = Depends(require_roles(UserRole.DOCTOR)),
) -> TimeSlotResponse:
    try:
        return await service.create_slot(request)
    except DomainError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=exc.message,
        ) from exc


@router.get(
    "/available",
    response_model=list[TimeSlotResponse],
    status_code=status.HTTP_200_OK,
    summary="Danh sách khung giờ trống theo bác sĩ và ngày khám",
)
async def list_available_slots(
    doctor_id: UUID = Query(..., description="ID bác sĩ"),
    slot_date: date = Query(..., description="Ngày khám (YYYY-MM-DD)"),
    service: TimeSlotService = Depends(get_time_slot_service),
) -> list[TimeSlotResponse]:
    return await service.list_available_slots(doctor_id, slot_date)
