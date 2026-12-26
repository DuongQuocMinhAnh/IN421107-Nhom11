from dataclasses import dataclass
import re
from uuid import UUID, uuid4

from backend.src.domain.constants import MAX_LATE_CANCELLATIONS
from backend.src.domain.exceptions.domain_error import (
    DomainError,
    PatientBookingLockedError,
)

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PHONE_PATTERN = re.compile(r"^\+?\d{9,15}$")

@dataclass
class Patient:
    """Thực thể Bệnh nhân trong tầng domain."""

    id: UUID
    full_name: str
    email: str
    phone_number: str
    late_cancel_count: int = 0
    is_booking_locked: bool = False

    @classmethod
    def create(cls, full_name: str, email: str, phone_number: str) -> "Patient":
        """Khởi tạo bệnh nhân mới và kiểm tra tính hợp lệ của họ tên, email, SĐT."""
        cleaned_name = full_name.strip()
        cleaned_email = email.strip()
        cleaned_phone = phone_number.strip()

        if not cleaned_name:
            raise DomainError("Họ tên bệnh nhân không được để trống.")
        if not _EMAIL_PATTERN.match(cleaned_email):
            raise DomainError("Định dạng email không hợp lệ.")
        if not _PHONE_PATTERN.match(cleaned_phone):
            raise DomainError("Định dạng số điện thoại không hợp lệ.")

        return cls(
            id=uuid4(),
            full_name=cleaned_name,
            email=cleaned_email,
            phone_number=cleaned_phone,
        )

    def ensure_can_book(self) -> None:
        """Kiểm tra quyền đặt lịch; ném PatientBookingLockedError nếu tài khoản đang bị khóa."""
        if self.is_booking_locked:
            raise PatientBookingLockedError(
                f"Tài khoản bệnh nhân '{self.full_name}' đang bị khóa quyền đặt lịch."
            )

    def record_late_cancellation(
        self, max_allowed: int = MAX_LATE_CANCELLATIONS
    ) -> None:
        """Ghi nhận một lần hủy muộn và tự động khóa quyền đặt lịch khi đạt ngưỡng."""
        self.late_cancel_count += 1
        if self.late_cancel_count >= max_allowed:
            self.is_booking_locked = True

    def unlock_booking(self) -> None:
        """Mở khóa quyền đặt lịch và đặt lại bộ đếm hủy muộn về 0."""
        self.is_booking_locked = False
        self.late_cancel_count = 0
