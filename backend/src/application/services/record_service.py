from uuid import UUID

from src.application.dtos.doctor_record_dto import (
    CreateMedicalRecordRequest,
    MedicalRecordResponse,
)
from src.application.interfaces.repositories import (
    IAppointmentRepository,
    IMedicalRecordRepository,
)
from src.domain.entities.medical_record import MedicalRecord
from src.domain.exceptions.domain_error import (
    DomainError,
    EntityNotFoundError,
)


class MedicalRecordService:
    def __init__(
        self,
        appointment_repo: IAppointmentRepository,
        record_repo: IMedicalRecordRepository,
    ) -> None:
        self._appointment_repo = appointment_repo
        self._record_repo = record_repo

    async def create_record(
        self, request: CreateMedicalRecordRequest
    ) -> MedicalRecordResponse:
        appointment = await self._appointment_repo.get_by_id(request.appointment_id)
        if appointment is None:
            raise EntityNotFoundError(
                f"Không tìm thấy lịch hẹn {request.appointment_id}."
            )

        existing = await self._record_repo.get_by_appointment_id(appointment.id)
        if existing is not None:
            raise DomainError("Lịch hẹn này đã có hồ sơ bệnh án.")

        # MedicalRecord.create() tự kiểm tra status == CHECKED_IN và chuyển sang COMPLETED
        record = MedicalRecord.create(
            appointment=appointment,
            symptoms=request.symptoms,
            diagnosis=request.diagnosis,
            prescription=request.prescription,
        )
        await self._appointment_repo.save(appointment)
        saved = await self._record_repo.save(record)
        return MedicalRecordResponse.from_entity(saved)

    async def get_by_appointment(
        self, appointment_id: UUID
    ) -> MedicalRecordResponse:
        record = await self._record_repo.get_by_appointment_id(appointment_id)
        if record is None:
            raise EntityNotFoundError(
                f"Chưa có hồ sơ bệnh án cho lịch hẹn {appointment_id}."
            )
        return MedicalRecordResponse.from_entity(record)