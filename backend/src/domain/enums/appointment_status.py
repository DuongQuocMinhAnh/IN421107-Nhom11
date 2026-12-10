from enum import Enum

class AppointmentStatus(str, Enum):
    """Trạng thái của một lịch hẹn khám bệnh."""

    CONFIRMED = "CONFIRMED"
    CHECKED_IN = "CHECKED_IN"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
