"""Shared pytest fixtures for ClinicHub unit tests."""

from datetime import date, time

import pytest

from backend.src.domain.constants import MAX_LATE_CANCELLATIONS
from backend.src.domain.entities.appointment import Appointment
from backend.src.domain.entities.doctor import Doctor
from backend.src.domain.entities.patient import Patient
from backend.src.domain.entities.time_slot import TimeSlot


@pytest.fixture
def sample_patient() -> Patient:
    """Return a valid, unlocked Patient entity."""
    return Patient.create(
        full_name="Nguyen Van A",
        email="nguyenvana@example.com",
        phone_number="0901234567",
    )


@pytest.fixture
def locked_patient() -> Patient:
    """Return a Patient entity locked due to reaching max late cancellations."""
    patient = Patient.create(
        full_name="Tran Thi B",
        email="tranthib@example.com",
        phone_number="0912345678",
    )
    for _ in range(MAX_LATE_CANCELLATIONS):
        patient.record_late_cancellation()
    return patient


@pytest.fixture
def sample_doctor() -> Doctor:
    """Return a valid Doctor entity."""
    return Doctor.create(
        full_name="BS. Le Van C",
        specialty="Noi tong quat",
        license_number="CCHN-001234",
    )


@pytest.fixture
def sample_time_slot(sample_doctor: Doctor) -> TimeSlot:
    """Return an available (unbooked) TimeSlot entity."""
    return TimeSlot.create(
        doctor_id=sample_doctor.id,
        slot_date=date(2026, 12, 15),
        start_time=time(8, 0),
        end_time=time(9, 0),
    )


@pytest.fixture
def booked_time_slot(sample_doctor: Doctor) -> TimeSlot:
    """Return an already-booked TimeSlot entity."""
    slot = TimeSlot.create(
        doctor_id=sample_doctor.id,
        slot_date=date(2026, 12, 15),
        start_time=time(9, 0),
        end_time=time(10, 0),
    )
    slot.reserve()
    return slot


@pytest.fixture
def sample_appointment(
    sample_patient: Patient,
    booked_time_slot: TimeSlot,
) -> Appointment:
    """Return a CONFIRMED Appointment entity."""
    return Appointment.create(
        patient_id=sample_patient.id,
        time_slot_id=booked_time_slot.id,
        appointment_date=booked_time_slot.slot_date,
        qr_token="QR-SAMPLE-001",
    )
