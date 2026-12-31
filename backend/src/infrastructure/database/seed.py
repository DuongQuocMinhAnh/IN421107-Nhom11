import asyncio
from datetime import date, time
from uuid import UUID

from src.infrastructure.database.orm_models import DoctorORM, PatientORM, TimeSlotORM
from src.infrastructure.database.session import AsyncSessionLocal

DOCTOR_ID = UUID("11111111-1111-1111-1111-111111111111")
PATIENT_ID = UUID("22222222-2222-2222-2222-222222222222")
SLOT_ID = UUID("33333333-3333-3333-3333-333333333333")


async def seed_data() -> None:
    async with AsyncSessionLocal() as session:
        if not await session.get(DoctorORM, DOCTOR_ID):
            session.add(
                DoctorORM(
                    id=DOCTOR_ID,
                    full_name="BS. Le Van C",
                    specialty="Noi khoa",
                    email="bs.levanc@clinichub.vn",
                )
            )
        if not await session.get(PatientORM, PATIENT_ID):
            session.add(
                PatientORM(
                    id=PATIENT_ID,
                    full_name="Nguyen Van A",
                    email="vana@example.com",
                    phone_number="0901234567",
                    late_cancel_count=0,
                    is_booking_locked=False,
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
    print("Seed dữ liệu mẫu thành công!")


if __name__ == "__main__":
    asyncio.run(seed_data())