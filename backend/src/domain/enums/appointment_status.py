from enum import Enum


class AppointmentStatus(str, Enum):
    """Lifecycle states of a clinic appointment."""

    BOOKED = "BOOKED"
    CHECKED_IN = "CHECKED_IN"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
