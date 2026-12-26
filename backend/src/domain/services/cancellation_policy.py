from abc import ABC, abstractmethod
from datetime import datetime, timedelta


class CancellationPolicyStrategy(ABC):
    """Giao diện chiến lược kiểm tra hủy lịch muộn (Strategy Pattern)."""

    @abstractmethod
    def is_late_cancellation(
        self, cancelled_at: datetime, slot_start: datetime
    ) -> bool:
        """Trả về True nếu việc hủy lịch bị tính là hủy muộn."""
        raise NotImplementedError


class StandardTwoHourCancellationPolicy(CancellationPolicyStrategy):
    """Hủy trước >= 2 giờ là hợp lệ; dưới 2 giờ là hủy muộn."""

    DEFAULT_THRESHOLD_HOURS = 2

    def __init__(self, threshold_hours: int = DEFAULT_THRESHOLD_HOURS) -> None:
        if threshold_hours <= 0:
            raise ValueError("threshold_hours must be greater than 0.")
        self._threshold = timedelta(hours=threshold_hours)

    def is_late_cancellation(
        self, cancelled_at: datetime, slot_start: datetime
    ) -> bool:
        if cancelled_at >= slot_start:
            return True
        return (slot_start - cancelled_at) < self._threshold