from datetime import date
from uuid import UUID, uuid4

from src.application.factories.appointment_factory import AppointmentFactory
from src.application.interfaces.qr_generator import IQrGenerator
from src.application.observers.booking_event_dispatcher import (
    BookingEventDispatcher,
    EmailNotificationObserver,
    LoggingNotificationObserver,
)
from src.domain.entities.appointment import Appointment
from src.domain.enums.appointment_status import AppointmentStatus


class _FakeQrGenerator(IQrGenerator):
    """Fake QR generator for testing AppointmentFactory without external libraries."""

    def generate_token(self, appointment_id: UUID, appointment_date: date) -> str:
        return f"QR:{appointment_id}:{appointment_date.isoformat()}"

    def verify_token(self, token: str, expected_date: date) -> UUID:
        parts = token.split(":")
        return UUID(parts[1])

    def render_qr_image(self, token: str) -> bytes:
        return b"fake-png-bytes"


def test_appointment_factory_generates_qr_token_and_creates_appointment() -> None:
    # Arrange
    qr_generator = _FakeQrGenerator()
    factory = AppointmentFactory(qr_generator=qr_generator)
    patient_id = uuid4()
    time_slot_id = uuid4()
    appointment_date = date(2026, 12, 25)

    # Act
    appointment = factory.create_appointment(
        patient_id=patient_id,
        time_slot_id=time_slot_id,
        appointment_date=appointment_date,
    )

    # Assert
    assert isinstance(appointment, Appointment)
    assert appointment.patient_id == patient_id
    assert appointment.time_slot_id == time_slot_id
    assert appointment.appointment_date == appointment_date
    assert appointment.status == AppointmentStatus.CONFIRMED
    assert appointment.qr_token == f"QR:{appointment.id}:2026-12-25"


def test_dispatcher_notifies_all_attached_observers() -> None:
    # Arrange
    dispatcher = BookingEventDispatcher()
    logging_observer = LoggingNotificationObserver()
    email_observer = EmailNotificationObserver()
    dispatcher.attach(logging_observer)
    dispatcher.attach(email_observer)
    payload = {"patient_email": "patient@clinichub.local", "appointment_id": "123"}

    # Act
    dispatcher.notify("APPOINTMENT_BOOKED", payload)

    # Assert
    assert len(logging_observer.logged_events) == 1
    assert logging_observer.logged_events[0] == ("APPOINTMENT_BOOKED", payload)
    assert len(email_observer.sent_emails) == 1
    assert email_observer.sent_emails[0]["recipient"] == "patient@clinichub.local"
    assert email_observer.sent_emails[0]["event_name"] == "APPOINTMENT_BOOKED"


def test_dispatcher_detach_stops_notifications() -> None:
    # Arrange
    dispatcher = BookingEventDispatcher()
    logging_observer = LoggingNotificationObserver()
    email_observer = EmailNotificationObserver()
    dispatcher.attach(logging_observer)
    dispatcher.attach(email_observer)
    dispatcher.detach(email_observer)

    # Act
    dispatcher.notify("APPOINTMENT_CANCELLED", {"patient_email": "a@b.com"})

    # Assert
    assert len(logging_observer.logged_events) == 1
    assert len(email_observer.sent_emails) == 0