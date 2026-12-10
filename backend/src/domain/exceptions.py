class DomainError(Exception):
    """Lớp ngoại lệ gốc cho các lỗi nghiệp vụ trong tầng domain."""


class SlotAlreadyBookedError(DomainError):
    """Khung giờ khám đã được đặt trước."""


class PatientBookingLockedError(DomainError):
    """Tài khoản bệnh nhân đang bị khóa quyền đặt lịch."""


class InvalidAppointmentStateError(DomainError):
    """Trạng thái lịch hẹn không hợp lệ cho thao tác hiện tại."""


class InvalidCheckInDateError(DomainError):
    """Ngày thực hiện check-in không khớp với ngày khám của lịch hẹn."""
