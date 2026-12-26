from abc import ABC, abstractmethod
from typing import Any


class INotificationObserver(ABC):
    """Abstract observer interface for reacting to booking lifecycle events."""

    @abstractmethod
    def update(self, event_name: str, payload: dict[str, Any]) -> None:
        """Handle a booking event notification with its associated payload."""
