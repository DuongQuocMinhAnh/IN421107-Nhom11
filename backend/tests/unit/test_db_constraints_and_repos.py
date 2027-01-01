from datetime import date, time
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from sqlalchemy import UniqueConstraint

from src.domain.entities.patient import Patient
from src.domain.entities.time_slot import TimeSlot
from src.infrastructure.database.orm_models import (
    AppointmentORM,
    DoctorORM,
    MedicalRecordORM,
    PatientORM,
    RefreshTokenORM,
    TimeSlotORM,
)
from src.infrastructure.repositories.pg_patient_repo import PgPatientRepository
from src.infrastructure.repositories.pg_time_slot_repo import PgTimeSlotRepository


def test_orm_unique_and_foreign_key_constraints():
    # Kiểm tra ràng buộc UNIQUE chống trùng time_slot_id trên bảng appointments
    appt_constraints = [
        c for c in AppointmentORM.__table__.constraints if isinstance(c, UniqueConstraint)
    ]
    assert any(
        c.name == "uq_appointments_time_slot_id"
        and [col.name for col in c.columns] == ["time_slot_id"]
        for c in appt_constraints
    )

    # Kiểm tra khóa ngoại từ time_slots -> doctors và appointments -> patients/time_slots
    slot_fks = {fk.target_fullname for fk in TimeSlotORM.__table__.foreign_keys}
    assert "doctors.id" in slot_fks

    appt_fks = {fk.target_fullname for fk in AppointmentORM.__table__.foreign_keys}
    assert {"patients.id", "time_slots.id"}.issubset(appt_fks)

    # Kiểm tra cột bảo mật & bảng refresh_tokens
    assert "password_hash" in PatientORM.__table__.columns
    assert "role" in PatientORM.__table__.columns
    assert "password_hash" in DoctorORM.__table__.columns
    assert "token_hash" in RefreshTokenORM.__table__.columns
    assert MedicalRecordORM.__table__.columns["appointment_id"].unique is True


@pytest.mark.asyncio
async def test_pg_patient_repository_get_and_save():
    session = AsyncMock()
    repo = PgPatientRepository(session)
    patient = Patient.create(
        full_name="Nguyễn Văn A",
        email="vana@example.com",
        phone_number="0901234567",
    )

    # Test save (insert mới khi get trả về None)
    session.get.return_value = None
    session.add = MagicMock()
    saved = await repo.save(patient)
    assert saved.id == patient.id
    session.add.assert_called_once()
    session.commit.assert_awaited_once()

    # Test get_by_id trả về đúng Domain Entity
    session.get.return_value = PatientORM(
        id=patient.id,
        full_name=patient.full_name,
        email=patient.email,
        phone_number=patient.phone_number,
        late_cancel_count=0,
        is_booking_locked=False,
    )
    found = await repo.get_by_id(patient.id)
    assert found is not None
    assert found.email == "vana@example.com"


@pytest.mark.asyncio
async def test_pg_time_slot_repository_save_and_list():
    session = AsyncMock()
    repo = PgTimeSlotRepository(session)
    slot = TimeSlot.create(
        doctor_id=uuid4(),
        slot_date=date(2026, 12, 31),
        start_time=time(9, 0),
        end_time=time(9, 30),
    )

    session.get.return_value = None
    session.add = MagicMock()
    saved = await repo.save(slot)
    assert saved.is_booked is False
    session.add.assert_called_once()
    session.commit.assert_awaited_once()