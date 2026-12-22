from dataclasses import dataclass
from datetime import date, time
from uuid import UUID, uuid4

from backend.src.domain.exceptions.domain_error import (
    DomainError,
    SlotAlreadyBookedError,
)


@dataclass
class TimeSlot:
    """Thực thể Khung giờ khám trong tầng domain."""

    id: UUID
    doctor_id: UUID
    slot_date: date
    start_time: time
    end_time: time
    is_booked: bool = False

    @classmethod
    def create(
        cls,
        doctor_id: UUID,
        slot_date: date,
        start_time: time,
        end_time: time,
    ) -> "TimeSlot":
        """Khởi tạo khung giờ khám mới và kiểm tra start_time < end_time."""
        if start_time >= end_time:
            raise DomainError("Thời gian bắt đầu phải nhỏ hơn thời gian kết thúc.")

        return cls(
            id=uuid4(),
            doctor_id=doctor_id,
            slot_date=slot_date,
            start_time=start_time,
            end_time=end_time,
        )

    def reserve(self) -> None:
        """Đặt khung giờ; ném SlotAlreadyBookedError nếu khung giờ đã được đặt."""
        if self.is_booked:
            raise SlotAlreadyBookedError("Khung giờ này đã được đặt trước.")
        self.is_booked = True

    def release(self) -> None:
        """Giải phóng khung giờ khi lịch hẹn bị hủy."""
        self.is_booked = False
