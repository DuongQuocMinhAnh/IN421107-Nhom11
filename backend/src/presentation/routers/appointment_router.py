"""FastAPI router for appointment booking, paginated listing, and cancellation."""

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from src.application.dtos.appointment_dto import (
    AppointmentResponse,
    CancelAppointmentRequest,
    CreateAppointmentRequest,
    PaginatedAppointmentsResponse,
)
from src.application.services.booking_service import BookingService
from src.domain.enums.appointment_status import AppointmentStatus
from src.presentation.dependencies import get_booking_service

router = APIRouter(prefix="/api/appointments", tags=["Appointments"])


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
    # DomainError is automatically converted to RFC 9457 ProblemDetails globally.
    return await booking_service.book_appointment(request)


@router.get(
    "",
    response_model=PaginatedAppointmentsResponse,
    status_code=status.HTTP_200_OK,
    summary="Danh sách lịch hẹn (có phân trang & bộ lọc)",
)
async def list_appointments(
    page: int = Query(default=1, ge=1, description="Số trang (bắt đầu từ 1)"),
    page_size: int = Query(
        default=20, ge=1, le=100, description="Số lượng lịch hẹn mỗi trang"
    ),
    patient_id: UUID | None = Query(default=None, description="Lọc theo ID bệnh nhân"),
    appointment_status: AppointmentStatus | None = Query(
        default=None,
        alias="status",
        description="Lọc theo trạng thái lịch hẹn",
    ),
    appointment_date: date | None = Query(
        default=None,
        description="Lọc theo ngày khám (YYYY-MM-DD)",
    ),
    booking_service: BookingService = Depends(get_booking_service),
) -> PaginatedAppointmentsResponse:
    return await booking_service.list_appointments_paginated(
        page=page,
        page_size=page_size,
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
    return await booking_service.get_appointment(appointment_id)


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
    return await booking_service.cancel_appointment(
        appointment_id=appointment_id,
        request=request,
    )
