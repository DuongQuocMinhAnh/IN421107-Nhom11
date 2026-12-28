class DomainError(Exception):
    def __init__(self, message: str, code: str = "DOMAIN_ERROR") -> None:
        self.message = message
        self.code = code
        super().__init__(message)

class SlotAlreadyBookedError(DomainError):
    def __init__(self, message: str, code: str = "SLOT_ALREADY_BOOKED") -> None:
        super().__init__(message, code)

class PatientBookingLockedError(DomainError):
    def __init__(self, message: str, code: str = "PATIENT_BOOKING_LOCKED") -> None:
        super().__init__(message, code)

class InvalidAppointmentStateError(DomainError):
    def __init__(self, message: str, code: str = "INVALID_APPOINTMENT_STATE") -> None:
        super().__init__(message, code)

class InvalidCheckInDateError(DomainError):
    def __init__(self, message: str, code: str = "INVALID_CHECK_IN_DATE") -> None:
        super().__init__(message, code)

class EntityNotFoundError(DomainError):
    def __init__(self, message: str, code: str = "ENTITY_NOT_FOUND") -> None:
        super().__init__(message, code)