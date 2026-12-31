from datetime import date
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from src.presentation.dependencies import get_time_slot_service
from src.presentation.auth_dependencies import require_role

from src.application.dtos.time_slot_dto import (
    CreateTimeSlotRequest,
    TimeSlotResponse,
)
from src.application.services.time_slot_service import TimeSlotService
from src.domain.exceptions.domain_error import DomainError

router = APIRouter(prefix="/slots", tags=["TimeSlots"])


@router.post("/", response_model=TimeSlotResponse, status_code=status.HTTP_201_CREATED)
async def create_slot(
    request: CreateTimeSlotRequest,
    service: TimeSlotService = Depends(get_time_slot_service),
    _current_user: dict = Depends(require_role("Doctor")),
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
)
async def list_available_slots(
    doctor_id: UUID = Query(...),
    slot_date: date = Query(...),
    service: TimeSlotService = Depends(get_time_slot_service),
) -> list[TimeSlotResponse]:
    return await service.list_available_slots(doctor_id, slot_date)