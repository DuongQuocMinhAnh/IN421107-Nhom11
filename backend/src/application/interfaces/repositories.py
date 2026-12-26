from abc import ABC, abstractmethod
from datetime import date
from uuid import UUID

from backend.src.domain.entities.appointment import Appointment
from backend.src.domain.entities.doctor import Doctor
from backend.src.domain.entities.patient import Patient
from backend.src.domain.entities.time_slot import TimeSlot


class IPatientRepository(ABC):
    @abstractmethod
    def get_by_id(self, patient_id: UUID) -> Patient | None:
        raise NotImplementedError

    @abstractmethod
    def get_by_email(self, email: str) -> Patient | None:
        raise NotImplementedError

    @abstractmethod
    def save(self, patient: Patient) -> Patient:
        raise NotImplementedError


class IDoctorRepository(ABC):
    @abstractmethod
    def get_by_id(self, doctor_id: UUID) -> Doctor | None:
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> list[Doctor]:
        raise NotImplementedError

    @abstractmethod
    def save(self, doctor: Doctor) -> Doctor:
        raise NotImplementedError


class ITimeSlotRepository(ABC):
    @abstractmethod
    def get_by_id(self, time_slot_id: UUID) -> TimeSlot | None:
        raise NotImplementedError

    @abstractmethod
    def list_available_by_doctor(
        self, doctor_id: UUID, slot_date: date
    ) -> list[TimeSlot]:
        raise NotImplementedError

    @abstractmethod
    def save(self, time_slot: TimeSlot) -> TimeSlot:
        raise NotImplementedError


class IAppointmentRepository(ABC):
    @abstractmethod
    def get_by_id(self, appointment_id: UUID) -> Appointment | None:
        raise NotImplementedError

    @abstractmethod
    def get_by_qr_token(self, qr_token: str) -> Appointment | None:
        raise NotImplementedError

    @abstractmethod
    def list_by_patient(self, patient_id: UUID) -> list[Appointment]:
        raise NotImplementedError

    @abstractmethod
    def save(self, appointment: Appointment) -> Appointment:
        raise NotImplementedError