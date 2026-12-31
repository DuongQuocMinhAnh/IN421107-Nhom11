from datetime import date, datetime, timezone
import math
from uuid import UUID

from src.application.dtos.appointment_dto import (
    AppointmentResponse,
    CancelAppointmentRequest,
    CreateAppointmentRequest,
    PaginatedAppointmentsResponse,
)
from src.application.factories.appointment_factory import AppointmentFactory
from src.application.interfaces.repositories import (
    IAppointmentRepository,
    IPatientRepository,
    ITimeSlotRepository,
)
from src.application.observers.booking_event_dispatcher import BookingEventDispatcher
from src.domain.entities.appointment import Appointment
from src.domain.enums.appointment_status import AppointmentStatus
from src.domain.exceptions.domain_error import EntityNotFoundError
from src.domain.services.cancellation_policy import (
    CancellationPolicyStrategy,
    StandardTwoHourCancellationPolicy,
)


class BookingService:
    def __init__(
        self,
        patient_repo: IPatientRepository,
        time_slot_repo: ITimeSlotRepository,
        appointment_repo: IAppointmentRepository,
        appointment_factory: AppointmentFactory,
        event_dispatcher: BookingEventDispatcher,
        cancellation_policy: CancellationPolicyStrategy | None = None,
    ) -> None:
        self._patient_repo = patient_repo
        self._time_slot_repo = time_slot_repo
        self._appointment_repo = appointment_repo
        self._appointment_factory = appointment_factory
        self._event_dispatcher = event_dispatcher
        self._cancellation_policy = (
            cancellation_policy or StandardTwoHourCancellationPolicy()
        )

    async def book_appointment(
        self, request: CreateAppointmentRequest
    ) -> AppointmentResponse:
        patient = await self._patient_repo.get_by_id(request.patient_id)
        if patient is None:
            raise EntityNotFoundError(
                f"Không tìm thấy bệnh nhân với ID '{request.patient_id}'."
            )
        patient.ensure_can_book()

        time_slot = await self._time_slot_repo.get_by_id(request.time_slot_id)
        if time_slot is None:
            raise EntityNotFoundError(
                f"Không tìm thấy khung giờ với ID '{request.time_slot_id}'."
            )
        time_slot.reserve()

        appointment: Appointment = self._appointment_factory.create_appointment(
            patient_id=patient.id,
            time_slot_id=time_slot.id,
            appointment_date=time_slot.slot_date,
        )

        await self._time_slot_repo.save(time_slot)
        saved_appointment = await self._appointment_repo.save(appointment)

        self._event_dispatcher.notify(
            "APPOINTMENT_BOOKED",
            {
                "appointment_id": str(saved_appointment.id),
                "patient_id": str(patient.id),
                "patient_email": patient.email,
                "time_slot_id": str(time_slot.id),
                "appointment_date": saved_appointment.appointment_date.isoformat(),
                "status": saved_appointment.status.value,
            },
        )
        return AppointmentResponse.from_entity(saved_appointment)

    async def cancel_appointment(
        self,
        appointment_id: UUID,
        request: CancelAppointmentRequest | None = None,
    ) -> AppointmentResponse:
        appointment = await self._appointment_repo.get_by_id(appointment_id)
        if appointment is None:
            raise EntityNotFoundError(
                f"Không tìm thấy lịch hẹn với ID '{appointment_id}'."
            )

        patient = await self._patient_repo.get_by_id(appointment.patient_id)
        if patient is None:
            raise EntityNotFoundError(
                f"Không tìm thấy bệnh nhân với ID '{appointment.patient_id}'."
            )

        time_slot = await self._time_slot_repo.get_by_id(appointment.time_slot_id)
        if time_slot is None:
            raise EntityNotFoundError(
                f"Không tìm thấy khung giờ với ID '{appointment.time_slot_id}'."
            )

        cancelled_at = (
            request.cancelled_at
            if request is not None and request.cancelled_at is not None
            else datetime.now(timezone.utc)
        )
        slot_start = datetime.combine(
            time_slot.slot_date,
            time_slot.start_time,
            tzinfo=cancelled_at.tzinfo,
        )

        appointment.cancel()
        time_slot.release()

        is_late = self._cancellation_policy.is_late_cancellation(
            cancelled_at=cancelled_at,
            slot_start=slot_start,
        )
        if is_late:
            patient.record_late_cancellation()
            await self._patient_repo.save(patient)

        await self._time_slot_repo.save(time_slot)
        saved_appointment = await self._appointment_repo.save(appointment)

        self._event_dispatcher.notify(
            "APPOINTMENT_CANCELLED",
            {
                "appointment_id": str(saved_appointment.id),
                "patient_id": str(patient.id),
                "patient_email": patient.email,
                "time_slot_id": str(time_slot.id),
                "is_late_cancel": is_late,
                "late_cancel_count": patient.late_cancel_count,
                "is_booking_locked": patient.is_booking_locked,
                "reason": request.reason if request is not None else None,
            },
        )
        return AppointmentResponse.from_entity(saved_appointment)

    async def get_appointment(self, appointment_id: UUID) -> AppointmentResponse:
        appointment = await self._appointment_repo.get_by_id(appointment_id)
        if appointment is None:
            raise EntityNotFoundError(
                f"Không tìm thấy lịch hẹn với ID '{appointment_id}'."
            )
        return AppointmentResponse.from_entity(appointment)

    async def list_appointments(
        self,
        patient_id: UUID | None = None,
        status: AppointmentStatus | None = None,
        appointment_date: datetime | None = None,
    ) -> list[AppointmentResponse]:
        if patient_id is None:
            return []
        appointments = await self._appointment_repo.list_by_patient(patient_id)
        if status is not None:
            appointments = [a for a in appointments if a.status == status]
        if appointment_date is not None:
            target = appointment_date.date()
            appointments = [a for a in appointments if a.appointment_date == target]
        return [AppointmentResponse.from_entity(a) for a in appointments]

    async def list_appointments_paginated(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        patient_id: UUID | None = None,
        status: AppointmentStatus | None = None,
        appointment_date: date | None = None,
    ) -> PaginatedAppointmentsResponse:
        items, total = await self._appointment_repo.list_paginated(
            page=page,
            page_size=page_size,
            patient_id=patient_id,
            status=status,
            appointment_date=appointment_date,
        )
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        return PaginatedAppointmentsResponse(
            items=[AppointmentResponse.from_entity(a) for a in items],
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages,
        )