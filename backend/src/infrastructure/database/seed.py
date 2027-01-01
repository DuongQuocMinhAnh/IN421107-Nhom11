"""Idempotent seed script for ClinicHub PostgreSQL database."""

import asyncio
from datetime import date, time
from uuid import UUID

from src.infrastructure.database.orm_models import (
    DoctorORM,
    PatientORM,
    SpecialtyORM,
    TimeSlotORM,
)
from src.infrastructure.database.session import AsyncSessionLocal
from src.infrastructure.security.argon2_hasher import Argon2PasswordHasher

SPECIALTY_ID = UUID("00000000-0000-0000-0000-000000000001")
DOCTOR_ID = UUID("11111111-1111-1111-1111-111111111111")
PATIENT_ID = UUID("22222222-2222-2222-2222-222222222222")
SLOT_ID = UUID("33333333-3333-3333-3333-333333333333")
ADMIN_ID = UUID("44444444-4444-4444-4444-444444444444")


async def seed_data() -> None:
    hasher = Argon2PasswordHasher()

    async with AsyncSessionLocal() as session:
        if not await session.get(SpecialtyORM, SPECIALTY_ID):
            session.add(
                SpecialtyORM(
                    id=SPECIALTY_ID,
                    name="Nội khoa",
                    description="Khám và điều trị các bệnh lý nội tổng quát",
                )
            )
        if not await session.get(DoctorORM, DOCTOR_ID):
            session.add(
                DoctorORM(
                    id=DOCTOR_ID,
                    full_name="BS. Lê Minh Khoa",
                    specialty="Nội khoa",
                    specialty_id=SPECIALTY_ID,
                    license_number="CCHN-001234",
                    email="doctor@clinichub.local",
                    password_hash=hasher.hash_password("Doctor@123"),
                    role="Doctor",
                )
            )
        if not await session.get(PatientORM, PATIENT_ID):
            session.add(
                PatientORM(
                    id=PATIENT_ID,
                    full_name="Nguyễn Văn An",
                    email="patient@clinichub.local",
                    phone_number="0901234567",
                    late_cancel_count=0,
                    is_booking_locked=False,
                    password_hash=hasher.hash_password("Patient@123"),
                    role="Patient",
                )
            )
        if not await session.get(PatientORM, ADMIN_ID):
            session.add(
                PatientORM(
                    id=ADMIN_ID,
                    full_name="Quản trị viên",
                    email="admin@clinichub.local",
                    phone_number="0900000000",
                    late_cancel_count=0,
                    is_booking_locked=False,
                    password_hash=hasher.hash_password("Admin@123"),
                    role="Admin",
                )
            )
        if not await session.get(TimeSlotORM, SLOT_ID):
            session.add(
                TimeSlotORM(
                    id=SLOT_ID,
                    doctor_id=DOCTOR_ID,
                    slot_date=date(2026, 12, 31),
                    start_time=time(9, 0),
                    end_time=time(9, 30),
                    is_booked=False,
                )
            )
        await session.commit()
    print("Seed dữ liệu mẫu (3 vai trò Argon2id) thành công!")


if __name__ == "__main__":
    asyncio.run(seed_data())