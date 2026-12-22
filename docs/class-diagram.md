# Domain Class Diagram — ĐT03: ClinicHub

> Sơ đồ lớp tầng Domain (thuần Python, không phụ thuộc framework) thể hiện 5 thực thể cốt lõi, kiểu liệt kê `AppointmentStatus`, bội số quan hệ và bảng khóa ngoại.

---

## 1. Sơ đồ lớp (Mermaid `classDiagram`)

```mermaid
classDiagram
    direction TB

    class AppointmentStatus {
        <<enumeration>>
        CONFIRMED
        CHECKED_IN
        COMPLETED
        CANCELLED
    }

    class Patient {
        +UUID id
        +str full_name
        +str email
        +str phone_number
        +int late_cancel_count
        +bool is_booking_locked
        +create(full_name, email, phone_number) Patient
        +ensure_can_book() void
        +record_late_cancellation(max_allowed) void
        +unlock_booking() void
    }

    class Doctor {
        +UUID id
        +str full_name
        +str specialty
        +str license_number
        +create(full_name, specialty, license_number) Doctor
    }

    class TimeSlot {
        +UUID id
        +UUID doctor_id
        +date slot_date
        +time start_time
        +time end_time
        +bool is_booked
        +create(doctor_id, slot_date, start_time, end_time) TimeSlot
        +reserve() void
        +release() void
    }

    class Appointment {
        +UUID id
        +UUID patient_id
        +UUID time_slot_id
        +date appointment_date
        +str qr_token
        +AppointmentStatus status
        +datetime created_at
        +create(patient_id, time_slot_id, appointment_date, qr_token) Appointment
        +check_in(check_in_date) void
        +complete() void
        +cancel() void
    }

    class MedicalRecord {
        +UUID id
        +UUID appointment_id
        +str symptoms
        +str diagnosis
        +str prescription
        +datetime recorded_at
        +create(appointment, symptoms, diagnosis, prescription) MedicalRecord
    }

    Doctor "1" --> "0..*" TimeSlot : opens
    Patient "1" --> "0..*" Appointment : books
    TimeSlot "1" --> "0..1" Appointment : assigned_to
    Appointment "1" --> "0..1" MedicalRecord : generates
    Appointment --> AppointmentStatus : uses
```

---

## 2. Bảng tổng hợp khóa ngoại (Foreign Keys)

| Thực thể chứa khóa ngoại | Thuộc tính khóa ngoại | Tham chiếu tới | Bội số quan hệ | Mô tả nghiệp vụ |
| --- | --- | --- | --- | --- |
| `TimeSlot` | `doctor_id` | `Doctor.id` | `1` Doctor — `0..*` TimeSlot | Mỗi khung giờ khám thuộc về một bác sĩ cụ thể. |
| `Appointment` | `patient_id` | `Patient.id` | `1` Patient — `0..*` Appointment | Một bệnh nhân có thể đặt nhiều lịch hẹn. |
| `Appointment` | `time_slot_id` | `TimeSlot.id` | `1` TimeSlot — `0..1` Appointment | Một khung giờ chỉ gắn với tối đa một lịch hẹn đang hiệu lực. |
| `MedicalRecord` | `appointment_id` | `Appointment.id` | `1` Appointment — `0..1` MedicalRecord | Một lịch hẹn đã `CHECKED_IN` tạo ra tối đa một hồ sơ bệnh án. |
