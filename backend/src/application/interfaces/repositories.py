"""Repository interfaces for the application layer."""

from abc import ABC, abstractmethod
from datetime import date
from uuid import UUID

from backend.src.domain.entities.patient import Patient
from backend.src.domain.entities.time_slot import TimeSlot


class IPatientRepository(ABC):
    """Abstract repository interface for Patient persistence."""

    @abstractmethod
    def get_by_id(self, patient_id: UUID) -> Patient | None:
        """Retrieve a patient by ID, or None if not found."""

    @abstractmethod
    def get_by_email(self, email: str) -> Patient | None:
        """Retrieve a patient by email, or None if not found."""

    @abstractmethod
    def save(self, patient: Patient) -> Patient:
        """Persist a new or updated patient entity."""


class ITimeSlotRepository(ABC):
    """Abstract repository interface for TimeSlot persistence."""

    @abstractmethod
    def get_by_id(self, slot_id: UUID) -> TimeSlot | None:
        """Retrieve a time slot by ID, or None if not found."""

    @abstractmethod
    def list_by_doctor_and_date(
        self, doctor_id: UUID, slot_date: date
    ) -> list[TimeSlot]:
        """List all time slots for a doctor on a given date."""

    @abstractmethod
    def save(self, time_slot: TimeSlot) -> TimeSlot:
        """Persist a new or updated time slot entity."""
