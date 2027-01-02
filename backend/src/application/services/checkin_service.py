from datetime import date

from src.application.dtos.appointment_dto import AppointmentResponse
from src.application.interfaces.qr_generator import IQrGenerator
from src.application.interfaces.repositories import IAppointmentRepository
from src.domain.exceptions.domain_error import EntityNotFoundError


class CheckInService:
    """Verify signed QR token and transition appointment status to CHECKED_IN."""

    def __init__(
        self,
        appointment_repo: IAppointmentRepository,
        qr_generator: IQrGenerator,
    ) -> None:
        self._appointment_repo = appointment_repo
        self._qr_generator = qr_generator

    async def check_in_by_qr(
        self,
        qr_token: str,
        check_in_date: date | None = None,
    ) -> AppointmentResponse:
        target_date = check_in_date or date.today()

        # 1. Xác thực chữ ký HMAC-SHA256 & đúng ngày khám
        appointment_id = self._qr_generator.verify_token(
            token=qr_token.strip(),
            expected_date=target_date,
        )

        # 2. Tìm lịch hẹn trong repository
        appointment = await self._appointment_repo.get_by_id(appointment_id)
        if appointment is None:
            raise EntityNotFoundError("Không tìm thấy lịch hẹn tương ứng với mã QR.")

        # 3. Kiểm tra trạng thái & ngày khám (chặn lịch đã check-in / hủy / hoàn tất)
        appointment.check_in(target_date)

        # 4. Lưu lại và trả DTO
        saved = await self._appointment_repo.save(appointment)
        return AppointmentResponse.from_entity(saved)