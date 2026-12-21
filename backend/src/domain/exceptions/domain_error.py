class DomainError(Exception):
    """Base exception for domain business rule violations."""


class InvalidAppointmentStateError(DomainError):
    """Raised when an operation is attempted on an appointment in an invalid state."""
