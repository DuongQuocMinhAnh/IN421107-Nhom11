from abc import ABC, abstractmethod
from datetime import date
from uuid import UUID

from src.domain.entities.appointment import Appointment
from src.domain.entities.doctor import Doctor
from src.domain.entities.medical_record import MedicalRecord
from src.domain.entities.patient import Patient
from src.domain.entities.time_slot import TimeSlot
from src.domain.enums.appointment_status import AppointmentStatus


class IPatientRepository(ABC):
    @abstractmethod
    async def get_by_id(self, patient_id: UUID) -> Patient | None:
        raise NotImplementedError

    @abstractmethod
    async def get_by_email(self, email: str) -> Patient | None:
        raise NotImplementedError

    @abstractmethod
    async def save(self, patient: Patient) -> Patient:
        raise NotImplementedError


class IDoctorRepository(ABC):
    @abstractmethod
    async def get_by_id(self, doctor_id: UUID) -> Doctor | None:
        raise NotImplementedError

    @abstractmethod
    async def list_all(self) -> list[Doctor]:
        raise NotImplementedError

    @abstractmethod
    async def save(self, doctor: Doctor) -> Doctor:
        raise NotImplementedError


class ITimeSlotRepository(ABC):
    @abstractmethod
    async def get_by_id(self, time_slot_id: UUID) -> TimeSlot | None:
        raise NotImplementedError

    @abstractmethod
    async def list_available_by_doctor(
        self, doctor_id: UUID, slot_date: date
    ) -> list[TimeSlot]:
        raise NotImplementedError

    @abstractmethod
    async def save(self, time_slot: TimeSlot) -> TimeSlot:
        raise NotImplementedError


class IAppointmentRepository(ABC):
    @abstractmethod
    async def get_by_id(self, appointment_id: UUID) -> Appointment | None:
        raise NotImplementedError

    @abstractmethod
    async def get_by_qr_token(self, qr_token: str) -> Appointment | None:
        raise NotImplementedError

    @abstractmethod
    async def list_by_patient(self, patient_id: UUID) -> list[Appointment]:
        raise NotImplementedError

    @abstractmethod
    async def list_paginated(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        patient_id: UUID | None = None,
        status: AppointmentStatus | None = None,
        appointment_date: date | None = None,
    ) -> tuple[list[Appointment], int]:
        raise NotImplementedError

    @abstractmethod
    async def save(self, appointment: Appointment) -> Appointment:
        raise NotImplementedError


class IMedicalRecordRepository(ABC):
    @abstractmethod
    async def get_by_id(self, record_id: UUID) -> MedicalRecord | None:
        raise NotImplementedError

    @abstractmethod
    async def get_by_appointment_id(self, appointment_id: UUID) -> MedicalRecord | None:
        raise NotImplementedError

    @abstractmethod
    async def save(self, medical_record: MedicalRecord) -> MedicalRecord:
        raise NotImplementedError