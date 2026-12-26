import logging
from typing import Any

from backend.src.application.interfaces.notification_observer import INotificationObserver

logger = logging.getLogger(__name__)


class LoggingNotificationObserver(INotificationObserver):
    """Observer that logs booking lifecycle events."""

    def __init__(self) -> None:
        self.logged_events: list[tuple[str, dict[str, Any]]] = []

    def update(self, event_name: str, payload: dict[str, Any]) -> None:
        self.logged_events.append((event_name, payload))
        logger.info("Booking event [%s]: %s", event_name, payload)


class EmailNotificationObserver(INotificationObserver):
    """Observer that prepares/dispatches email notifications for booking events."""

    def __init__(self) -> None:
        self.sent_emails: list[dict[str, Any]] = []

    def update(self, event_name: str, payload: dict[str, Any]) -> None:
        recipient = payload.get("patient_email", "unknown@clinichub.local")
        subject = (
            "Xác nhận đặt lịch khám"
            if event_name == "APPOINTMENT_BOOKED"
            else "Thông báo hủy lịch khám"
        )
        email_record = {
            "recipient": recipient,
            "subject": subject,
            "event_name": event_name,
            "payload": payload,
        }
        self.sent_emails.append(email_record)


class BookingEventDispatcher:
    """Subject/Publisher that manages observers and broadcasts booking events."""

    def __init__(self) -> None:
        self._observers: list[INotificationObserver] = []

    def attach(self, observer: INotificationObserver) -> None:
        """Subscribe an observer if not already attached."""
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: INotificationObserver) -> None:
        """Unsubscribe an observer if currently attached."""
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event_name: str, payload: dict[str, Any]) -> None:
        """Notify all attached observers about a booking event."""
        for observer in list(self._observers):
            observer.update(event_name, payload)