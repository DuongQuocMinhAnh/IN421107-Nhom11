from abc import ABC, abstractmethod
from datetime import date
from uuid import UUID


class IQrGenerator(ABC):
    """Abstract interface for generating, verifying, and rendering appointment QR tokens."""

    @abstractmethod
    def generate_token(self, appointment_id: UUID, appointment_date: date) -> str:
        """Generate a signed QR payload/token bound to an appointment and its date."""

    @abstractmethod
    def verify_token(self, token: str, expected_date: date) -> UUID:
        """Verify a QR token for the expected date and return the appointment ID."""

    @abstractmethod
    def render_qr_image(self, token: str) -> bytes:
        """Render the QR token into PNG image bytes."""