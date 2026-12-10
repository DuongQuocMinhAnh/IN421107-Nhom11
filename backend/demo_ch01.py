"""Kịch bản CLI Demo Chương 1: Mô phỏng luồng nghiệp vụ chuẩn & các ca vi phạm DomainError."""

from dataclasses import dataclass, field
from datetime import date, datetime, time
from pathlib import Path
import sys
from uuid import UUID, uuid4

# Đảm bảo import được package `domain` từ `backend/src`
SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from domain.entities.appointment import Appointment
from domain.exceptions import (
    DomainError,
    InvalidCheckInDateError,
    PatientBookingLockedError,
    SlotAlreadyBookedError,
)


@dataclass
class Doctor:
    id: UUID
    full_name: str
    specialty: str


@dataclass
class TimeSlot:
    id: UUID
    doctor_id: UUID
    slot_date: date
    start_time: time
    end_time: time
    is_booked: bool = False

    def mark_booked(self) -> None:
        if self.is_booked:
            raise SlotAlreadyBookedError("Khung giờ này đã có bệnh nhân đặt.")
        self.is_booked = True


@dataclass
class Patient:
    id: UUID
    full_name: str
    phone: str
    late_cancel_count: int = 0
    is_locked: bool = False

    def ensure_can_book(self) -> None:
        if self.is_locked:
            raise PatientBookingLockedError(
                f"Tài khoản bệnh nhân '{self.full_name}' đã bị khóa do hủy muộn {self.late_cancel_count} lần."
            )

    def record_late_cancel(self) -> None:
        self.late_cancel_count += 1
        if self.late_cancel_count >= 3:
            self.is_locked = True


@dataclass
class MedicalRecord:
    id: UUID
    appointment_id: UUID
    diagnosis: str
    prescription: str
    created_at: datetime = field(default_factory=datetime.now)


def book_appointment(patient: Patient, slot: TimeSlot) -> Appointment:
    patient.ensure_can_book()
    slot.mark_booked()
    return Appointment.create(
        patient_id=patient.id,
        time_slot_id=slot.id,
        appointment_date=slot.slot_date,
    )


def run_demo() -> None:
    visit_date = date(2026, 12, 10)
    print("=== CHƯƠNG 1 CLI DEMO: LUỒNG NGHIỆP VỤ CLINICHUB ===\n")

    # Bước 1: Tạo bác sĩ
    doctor = Doctor(id=uuid4(), full_name="BS. Nguyễn Văn An", specialty="Nội tổng quát")
    print(f"[Bước 1] Tạo bác sĩ: {doctor.full_name} ({doctor.specialty})")

    # Bước 2: Mở khung giờ khám
    slot = TimeSlot(
        id=uuid4(),
        doctor_id=doctor.id,
        slot_date=visit_date,
        start_time=time(9, 0),
        end_time=time(9, 30),
    )
    print(f"[Bước 2] Mở khung giờ: {slot.slot_date} {slot.start_time:%H:%M}-{slot.end_time:%H:%M}")

    # Bước 3: Tạo bệnh nhân
    patient = Patient(id=uuid4(), full_name="Trần Thị Bình", phone="0901234567")
    print(f"[Bước 3] Bệnh nhân: {patient.full_name} (SĐT: {patient.phone})")

    # Bước 4: Bệnh nhân đặt lịch
    appointment = book_appointment(patient, slot)
    print(
        f"[Bước 4] Đặt lịch thành công: id={appointment.id}, "
        f"status={appointment.status.value}, qr={appointment.qr_token[:8]}..."
    )

    # Bước 5: Check-in đúng ngày
    appointment.check_in(today=visit_date)
    print(f"[Bước 5] Check-in đúng ngày ({visit_date}): status={appointment.status.value}")

    # Bước 6: Hoàn tất khám & ghi hồ sơ bệnh án
    appointment.complete()
    record = MedicalRecord(
        id=uuid4(),
        appointment_id=appointment.id,
        diagnosis="Viêm họng cấp",
        prescription="Paracetamol 500mg, súc họng nước muối",
    )
    print(f"[Bước 6] Ghi hồ sơ bệnh án: chẩn đoán='{record.diagnosis}', status={appointment.status.value}")

    # Bước 7: Tóm tắt luồng chuẩn
    print(
        f"[Bước 7] Hoàn tất luồng chuẩn cho lịch hẹn {appointment.id} "
        f"(Hồ sơ: {record.id}, trạng thái cuối: {appointment.status.value})\n"
    )

    # Bước 8: Thử nghiệm các ca vi phạm luật để bắt DomainError
    print("=== BƯỚC 8: KIỂM THỬ CÁC CA VI PHẠM LUẬT (DomainError) ===")

    # 8.1 Đặt trùng giờ
    other_patient = Patient(id=uuid4(), full_name="Lê Minh Châu", phone="0909876543")
    try:
        book_appointment(other_patient, slot)
    except DomainError as exc:
        print(f"[8.1 Đặt trùng giờ] Bắt được {type(exc).__name__}: {exc}")

    # 8.2 Check-in sai ngày
    slot_2 = TimeSlot(
        id=uuid4(),
        doctor_id=doctor.id,
        slot_date=visit_date,
        start_time=time(10, 0),
        end_time=time(10, 30),
    )
    appt_2 = book_appointment(other_patient, slot_2)
    try:
        appt_2.check_in(today=date(2026, 12, 11))
    except InvalidCheckInDateError as exc:
        print(f"[8.2 Check-in sai ngày] Bắt được {type(exc).__name__}: {exc}")

    # 8.3 Hủy muộn 3 lần bị khóa tài khoản
    violator = Patient(id=uuid4(), full_name="Phạm Quốc Dũng", phone="0911222333")
    for idx in range(1, 4):
        temp_slot = TimeSlot(
            id=uuid4(),
            doctor_id=doctor.id,
            slot_date=visit_date,
            start_time=time(13 + idx, 0),
            end_time=time(13 + idx, 30),
        )
        temp_appt = book_appointment(violator, temp_slot)
        temp_appt.cancel()
        violator.record_late_cancel()

    extra_slot = TimeSlot(
        id=uuid4(),
        doctor_id=doctor.id,
        slot_date=visit_date,
        start_time=time(17, 0),
        end_time=time(17, 30),
    )
    try:
        book_appointment(violator, extra_slot)
    except PatientBookingLockedError as exc:
        print(f"[8.3 Hủy muộn 3 lần] Bắt được {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    run_demo()
