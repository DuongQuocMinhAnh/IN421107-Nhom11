from dataclasses import dataclass
from uuid import UUID, uuid4

from backend.src.domain.exceptions.domain_error import DomainError


@dataclass
class Doctor:
    """Domain entity representing a clinic doctor."""

    id: UUID
    full_name: str
    specialty: str
    license_number: str

    @classmethod
    def create(cls, full_name: str, specialty: str, license_number: str) -> "Doctor":
        """Validate required fields and create a new Doctor entity."""
        if not full_name or not full_name.strip():
            raise DomainError("Doctor full_name must not be empty.")
        if not specialty or not specialty.strip():
            raise DomainError("Doctor specialty must not be empty.")
        if not license_number or not license_number.strip():
            raise DomainError("Doctor license_number must not be empty.")

        return cls(
            id=uuid4(),
            full_name=full_name.strip(),
            specialty=specialty.strip(),
            license_number=license_number.strip(),
        )
