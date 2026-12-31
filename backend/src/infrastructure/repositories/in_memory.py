"""In-memory repository implementations for Chapter 3 (before PostgreSQL wiring)."""

from datetime import date
from uuid import UUID

from src.application.interfaces.qr_generator import IQrGenerator
from src.application.interfaces.repositories import (
    IAppointmentRepository,
    IDoctorRepository,
    IMedicalRecordRepository,
    IPatientRepository,
    ITimeSlotRepository,
)
from src.domain.entities.appointment import Appointment
from src.domain.entities.doctor import Doctor
from src.domain.entities.medical_record import MedicalRecord
from src.domain.entities.patient import Patient
from src.domain.entities.time_slot import TimeSlot
from src.domain.enums.appointment_status import AppointmentStatus
from src.domain.exceptions.domain_error import InvalidCheckInDateError


class InMemoryPatientRepository(IPatientRepository):
    def __init__(self) -> None:
        self._items: dict[UUID, Patient] = {}

    async def get_by_id(self, patient_id: UUID) -> Patient | None:
        return self._items.get(patient_id)

    async def get_by_email(self, email: str) -> Patient | None:
        normalized = email.strip().lower()
        return next(
            (p for p in self._items.values() if p.email.lower() == normalized),
            None,
        )

    async def save(self, patient: Patient) -> Patient:
        self._items[patient.id] = patient
        return patient


class InMemoryDoctorRepository(IDoctorRepository):
    def __init__(self) -> None:
        self._items: dict[UUID, Doctor] = {}

    async def get_by_id(self, doctor_id: UUID) -> Doctor | None:
        return self._items.get(doctor_id)

    async def list_all(self) -> list[Doctor]:
        return list(self._items.values())

    async def save(self, doctor: Doctor) -> Doctor:
        self._items[doctor.id] = doctor
        return doctor


class InMemoryTimeSlotRepository(ITimeSlotRepository):
    def __init__(self) -> None:
        self._items: dict[UUID, TimeSlot] = {}

    async def get_by_id(self, time_slot_id: UUID) -> TimeSlot | None:
        return self._items.get(time_slot_id)

    async def list_available_by_doctor(
        self, doctor_id: UUID, slot_date: date
    ) -> list[TimeSlot]:
        return [
            slot
            for slot in self._items.values()
            if slot.doctor_id == doctor_id
            and slot.slot_date == slot_date
            and not slot.is_booked
        ]

    async def save(self, time_slot: TimeSlot) -> TimeSlot:
        self._items[time_slot.id] = time_slot
        return time_slot


class InMemoryAppointmentRepository(IAppointmentRepository):
    def __init__(self) -> None:
        self._items: dict[UUID, Appointment] = {}

    async def get_by_id(self, appointment_id: UUID) -> Appointment | None:
        return self._items.get(appointment_id)

    async def get_by_qr_token(self, qr_token: str) -> Appointment | None:
        return next(
            (a for a in self._items.values() if a.qr_token == qr_token),
            None,
        )

    async def list_by_patient(self, patient_id: UUID) -> list[Appointment]:
        return [a for a in self._items.values() if a.patient_id == patient_id]

    async def list_paginated(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        patient_id: UUID | None = None,
        status: AppointmentStatus | None = None,
        appointment_date: date | None = None,
    ) -> tuple[list[Appointment], int]:
        items = list(self._items.values())
        if patient_id is not None:
            items = [a for a in items if a.patient_id == patient_id]
        if status is not None:
            items = [a for a in items if a.status == status]
        if appointment_date is not None:
            items = [a for a in items if a.appointment_date == appointment_date]
        items.sort(key=lambda a: a.created_at, reverse=True)
        total = len(items)
        start = (page - 1) * page_size
        return items[start : start + page_size], total

    async def save(self, appointment: Appointment) -> Appointment:
        self._items[appointment.id] = appointment
        return appointment


class InMemoryMedicalRecordRepository(IMedicalRecordRepository):
    def __init__(self) -> None:
        self._items: dict[UUID, MedicalRecord] = {}

    async def get_by_id(self, record_id: UUID) -> MedicalRecord | None:
        return self._items.get(record_id)

    async def get_by_appointment_id(self, appointment_id: UUID) -> MedicalRecord | None:
        return next(
            (r for r in self._items.values() if r.appointment_id == appointment_id),
            None,
        )

    async def save(self, medical_record: MedicalRecord) -> MedicalRecord:
        self._items[medical_record.id] = medical_record
        return medical_record


class SimpleQrGenerator(IQrGenerator):
    """Lightweight placeholder QR generator for Chapter 3 before signed QR is added."""

    def generate_token(self, appointment_id: UUID, appointment_date: date) -> str:
        return f"CH-QR:{appointment_id}:{appointment_date.isoformat()}"

    def verify_token(self, token: str, expected_date: date) -> UUID:
        parts = token.split(":")
        if len(parts) != 3 or parts[0] != "CH-QR":
            raise ValueError("Mã QR không hợp lệ.")
        token_date = date.fromisoformat(parts[2])
        if token_date != expected_date:
            raise InvalidCheckInDateError("Ngày trên mã QR không khớp ngày khám.")
        return UUID(parts[1])

    def render_qr_image(self, token: str) -> bytes:
        return token.encode("utf-8")
