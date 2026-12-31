from abc import ABC, abstractmethod
from datetime import date


class IStatisticsQuery(ABC):
    """Abstract read-only query interface for clinic appointment statistics."""

    @abstractmethod
    async def get_visit_count_by_specialty(
        self, start_date: date, end_date: date
    ) -> dict[str, int]:
        """Return the number of completed visits grouped by doctor specialty."""

    @abstractmethod
    async def get_slot_fill_rate(self, target_date: date) -> float:
        """Return the percentage (0.0 to 1.0) of booked time slots on a given date."""