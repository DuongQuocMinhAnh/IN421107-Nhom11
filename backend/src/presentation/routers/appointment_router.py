"""FastAPI router for appointment booking, viewing, and cancellation endpoints."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.application.dtos.appointment_dto import (
    AppointmentResponse,
    CancelAppointmentRequest,
    CreateAppointmentRequest,
)
from src.application.services.booking_service import BookingService
from src.domain.enums.appointment_status import AppointmentStatus
from src.domain.exceptions.domain_error import (
    DomainError,
    EntityNotFoundError,
    InvalidAppointmentStateError,
    PatientBookingLockedError,
    SlotAlreadyBookedError,
)
from src.presentation.dependencies import get_booking_service

router = APIRouter(prefix="/api/appointments", tags=["Appointments"])


def _raise_http_from_domain_error(exc: DomainError) -> None:
    if isinstance(exc, EntityNotFoundError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=exc.message
        ) from exc
    if isinstance(exc, PatientBookingLockedError):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=exc.message
        ) from exc
    if isinstance(exc, SlotAlreadyBookedError):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=exc.message
        ) from exc
    if isinstance(exc, InvalidAppointmentStateError):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=exc.message
        ) from exc
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST, detail=exc.message
    ) from exc


@router.post(
    "",
    response_model=AppointmentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Đặt lịch khám mới",
)
async def create_appointment(
    request: CreateAppointmentRequest,
    booking_service: BookingService = Depends(get_booking_service),
) -> AppointmentResponse:
    try:
        return await booking_service.book_appointment(request)
    except DomainError as exc:
        _raise_http_from_domain_error(exc)
        raise  # pragma: no cover


@router.get(
    "",
    response_model=list[AppointmentResponse],
    status_code=status.HTTP_200_OK,
    summary="Danh sách lịch hẹn theo bệnh nhân",
)
async def list_appointments(
    patient_id: UUID | None = Query(default=None, description="Lọc theo ID bệnh nhân"),
    appointment_status: AppointmentStatus | None = Query(
        default=None,
        alias="status",
        description="Lọc theo trạng thái lịch hẹn",
    ),
    appointment_date: datetime | None = Query(
        default=None,
        description="Lọc theo ngày khám",
    ),
    booking_service: BookingService = Depends(get_booking_service),
) -> list[AppointmentResponse]:
    return await booking_service.list_appointments(
        patient_id=patient_id,
        status=appointment_status,
        appointment_date=appointment_date,
    )


@router.get(
    "/{appointment_id}",
    response_model=AppointmentResponse,
    status_code=status.HTTP_200_OK,
    summary="Xem chi tiết lịch hẹn",
)
async def get_appointment(
    appointment_id: UUID,
    booking_service: BookingService = Depends(get_booking_service),
) -> AppointmentResponse:
    try:
        return await booking_service.get_appointment(appointment_id)
    except DomainError as exc:
        _raise_http_from_domain_error(exc)
        raise  # pragma: no cover


@router.post(
    "/{appointment_id}/cancel",
    response_model=AppointmentResponse,
    status_code=status.HTTP_200_OK,
    summary="Hủy lịch hẹn",
)
async def cancel_appointment(
    appointment_id: UUID,
    request: CancelAppointmentRequest | None = None,
    booking_service: BookingService = Depends(get_booking_service),
) -> AppointmentResponse:
    try:
        return await booking_service.cancel_appointment(
            appointment_id=appointment_id,
            request=request,
        )
    except DomainError as exc:
        _raise_http_from_domain_error(exc)
        raise  # pragma: no cover
