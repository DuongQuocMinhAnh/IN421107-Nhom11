"""Global Exception Handlers following RFC 9457 (Problem Details for HTTP APIs)."""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from src.domain.exceptions.domain_error import (
    DomainError,
    EntityNotFoundError,
    InvalidAppointmentStateError,
    InvalidCheckInDateError,
    PatientBookingLockedError,
    SlotAlreadyBookedError,
)
from src.infrastructure.logging.logging_config import get_logger

PROBLEM_JSON_MEDIA_TYPE = "application/problem+json"
logger = get_logger(__name__)


def _resolve_problem_metadata(exc: DomainError) -> tuple[int, str]:
    """Map a DomainError subclass to (HTTP status code, human-readable title)."""
    if isinstance(exc, EntityNotFoundError):
        return status.HTTP_404_NOT_FOUND, "Resource Not Found"
    if isinstance(exc, PatientBookingLockedError):
        return status.HTTP_403_FORBIDDEN, "Patient Booking Locked"
    if isinstance(exc, SlotAlreadyBookedError):
        return status.HTTP_409_CONFLICT, "Time Slot Already Booked"
    if isinstance(exc, InvalidAppointmentStateError):
        return status.HTTP_409_CONFLICT, "Invalid Appointment State"
    if isinstance(exc, InvalidCheckInDateError):
        return status.HTTP_400_BAD_REQUEST, "Invalid Check-In Date"
    if exc.code.endswith("_NOT_FOUND"):
        return status.HTTP_404_NOT_FOUND, "Resource Not Found"
    return status.HTTP_400_BAD_REQUEST, "Domain Validation Error"


def _build_problem_response(
    *,
    request: Request,
    status_code: int,
    title: str,
    detail: str,
    error_code: str,
) -> JSONResponse:
    problem_type = f"https://clinichub.local/errors/{error_code.lower()}"
    body = {
        "type": problem_type,
        "title": title,
        "status": status_code,
        "detail": detail,
        "instance": str(request.url.path),
        "code": error_code,
    }
    return JSONResponse(
        status_code=status_code,
        content=body,
        media_type=PROBLEM_JSON_MEDIA_TYPE,
    )


async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
    status_code, title = _resolve_problem_metadata(exc)
    logger.warning(
        "domain_error",
        code=exc.code,
        status=status_code,
        path=str(request.url.path),
        detail=exc.message,
    )
    return _build_problem_response(
        request=request,
        status_code=status_code,
        title=title,
        detail=exc.message,
        error_code=exc.code,
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception(
        "unhandled_exception",
        path=str(request.url.path),
        error=str(exc),
    )
    return _build_problem_response(
        request=request,
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        title="Internal Server Error",
        detail="Đã xảy ra lỗi hệ thống không mong muốn. Vui lòng thử lại sau.",
        error_code="INTERNAL_SERVER_ERROR",
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register global RFC 9457 ProblemDetails exception handlers on FastAPI app."""
    app.add_exception_handler(DomainError, domain_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unhandled_exception_handler)
