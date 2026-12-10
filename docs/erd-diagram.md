```mermaid
erDiagram
    user_accounts {
        UUID id PK
        VARCHAR email UK
        VARCHAR password_hash
        VARCHAR role
        BOOLEAN is_active
        TIMESTAMPTZ created_at
    }

    specialties {
        UUID id PK
        VARCHAR name UK
        VARCHAR description
    }

    patients {
        UUID id PK
        UUID user_id FK
        VARCHAR full_name
        VARCHAR email_patient UK
        VARCHAR phone_number
        INT late_cancel_count
        BOOLEAN is_booking_locked
    }

    doctors {
        UUID id PK
        UUID user_id FK
        UUID specialty_id FK
        VARCHAR full_name
        VARCHAR email_doctor UK
        VARCHAR license_number UK
    }

    time_slots {
        UUID id PK
        UUID doctor_id FK
        DATE slot_date
        TIME start_time
        TIME end_time
        BOOLEAN is_booked
    }

    appointments {
        UUID id PK
        UUID patient_id FK
        UUID time_slot_id FK
        DATE appointment_date
        VARCHAR qr_token UK
        VARCHAR status
        TIMESTAMPTZ created_at
    }

    medical_records {
        UUID id PK
        UUID appointment_id FK
        VARCHAR symptoms
        VARCHAR diagnosis
        VARCHAR prescription
        TEXT notes
        TIMESTAMPTZ recorded_at
    }

    cancellation_histories {
        UUID id PK
        UUID appointment_id FK
        UUID patient_id FK
        VARCHAR reason
        BOOLEAN is_late_cancel
        TIMESTAMPTZ cancelled_at
    }

    notifications {
        UUID id PK
        UUID appointment_id FK
        UUID patient_id FK
        VARCHAR title
        VARCHAR message
        TIMESTAMPTZ scheduled_at
        VARCHAR status
        BOOLEAN is_sent
        TIMESTAMPTZ sent_at
    }

    user_accounts ||--o| patients : "liên kết (0..1)"
    user_accounts ||--o| doctors : "liên kết (0..1)"
    specialties ||--o{ doctors : "quản lý"
    doctors ||--o{ time_slots : "có khung giờ"
    patients ||--o{ appointments : "đặt lịch"
    time_slots ||--o{ appointments : "thuộc khung giờ"
    appointments ||--o| medical_records : "có bệnh án"
    appointments ||--o{ cancellation_histories : "lịch sử hủy"
    patients ||--o{ cancellation_histories : "thực hiện hủy"
    appointments ||--o{ notifications : "tạo thông báo"
    patients ||--o{ notifications : "nhận thông báo"

```