"""FastAPI Dependency Injection wiring for Chapter 3 (In-Memory repositories)."""

from datetime import date, time, timedelta
from functools import lru_cache
import os
from uuid import UUID

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.session import get_db_session
from src.infrastructure.repositories.pg_statistics_query import PgStatisticsQuery

from src.application.decorators.logging_repository_decorator import (
    LoggingRepositoryDecorator,
)
from src.application.factories.appointment_factory import AppointmentFactory
from src.application.interfaces.qr_generator import IQrGenerator
from src.application.interfaces.repositories import (
    IAppointmentRepository,
    IDoctorRepository,
    IMedicalRecordRepository,
    IPatientRepository,
    ITimeSlotRepository,
)
from src.application.observers.booking_event_dispatcher import (
    BookingEventDispatcher,
    EmailNotificationObserver,
    LoggingNotificationObserver,
)
from src.application.services.booking_service import BookingService
from src.application.services.patient_service import PatientService
from src.application.services.time_slot_service import TimeSlotService
from src.application.services.doctor_service import DoctorService
from src.application.services.record_service import MedicalRecordService
from src.application.services.checkin_service import CheckInService
from src.domain.entities.doctor import Doctor
from src.domain.entities.patient import Patient
from src.domain.entities.time_slot import TimeSlot
from src.domain.services.cancellation_policy import (
    CancellationPolicyStrategy,
    StandardTwoHourCancellationPolicy,
)
from src.infrastructure.qr.qr_code_generator import QrGeneratorService
from src.infrastructure.repositories.in_memory import (
    InMemoryAppointmentRepository,
    InMemoryDoctorRepository,
    InMemoryMedicalRecordRepository,
    InMemoryPatientRepository,
    InMemoryTimeSlotRepository,
)

# Fixed IDs for demo seed data so Swagger UI /docs is immediately testable in Chapter 3.
DEMO_PATIENT_ID = UUID("11111111-1111-1111-1111-111111111111")
DEMO_DOCTOR_ID = UUID("22222222-2222-2222-2222-222222222222")
DEMO_SLOT_1_ID = UUID("33333333-3333-3333-3333-333333333331")
DEMO_SLOT_2_ID = UUID("33333333-3333-3333-3333-333333333332")


class _InMemoryStore:
    """Singleton in-memory store pre-seeded with demo patient, doctor, and slots."""

    def __init__(self) -> None:
        self.patient_repo = InMemoryPatientRepository()
        self.doctor_repo = InMemoryDoctorRepository()
        self.time_slot_repo = InMemoryTimeSlotRepository()
        self.appointment_repo = InMemoryAppointmentRepository()
        self.medical_record_repo = InMemoryMedicalRecordRepository()

        tomorrow = date.today() + timedelta(days=1)
        demo_patient = Patient(
            id=DEMO_PATIENT_ID,
            full_name="Nguyễn Văn An",
            email="patient@clinichub.local",
            phone_number="0901234567",
        )
        demo_doctor = Doctor(
            id=DEMO_DOCTOR_ID,
            full_name="BS. Lê Minh Khoa",
            specialty="Nội tổng quát",
            license_number="CCHN-001234",
        )
        demo_slot_1 = TimeSlot(
            id=DEMO_SLOT_1_ID,
            doctor_id=DEMO_DOCTOR_ID,
            slot_date=tomorrow,
            start_time=time(8, 0),
            end_time=time(9, 0),
        )
        demo_slot_2 = TimeSlot(
            id=DEMO_SLOT_2_ID,
            doctor_id=DEMO_DOCTOR_ID,
            slot_date=tomorrow,
            start_time=time(9, 0),
            end_time=time(10, 0),
        )

        self.patient_repo._items[demo_patient.id] = demo_patient
        self.doctor_repo._items[demo_doctor.id] = demo_doctor
        self.time_slot_repo._items[demo_slot_1.id] = demo_slot_1
        self.time_slot_repo._items[demo_slot_2.id] = demo_slot_2


@lru_cache(maxsize=1)
def get_in_memory_store() -> _InMemoryStore:
    return _InMemoryStore()


def get_patient_repo(
    store: _InMemoryStore = Depends(get_in_memory_store),
) -> IPatientRepository:
    return LoggingRepositoryDecorator(store.patient_repo)  # type: ignore[return-value]


def get_doctor_repo(
    store: _InMemoryStore = Depends(get_in_memory_store),
) -> IDoctorRepository:
    return LoggingRepositoryDecorator(store.doctor_repo)  # type: ignore[return-value]


def get_time_slot_repo(
    store: _InMemoryStore = Depends(get_in_memory_store),
) -> ITimeSlotRepository:
    return LoggingRepositoryDecorator(store.time_slot_repo)  # type: ignore[return-value]


def get_appointment_repo(
    store: _InMemoryStore = Depends(get_in_memory_store),
) -> IAppointmentRepository:
    return LoggingRepositoryDecorator(store.appointment_repo)  # type: ignore[return-value]


def get_medical_record_repo(
    store: _InMemoryStore = Depends(get_in_memory_store),
) -> IMedicalRecordRepository:
    return LoggingRepositoryDecorator(store.medical_record_repo)  # type: ignore[return-value]


@lru_cache(maxsize=1)
def get_qr_generator() -> IQrGenerator:
    secret = os.getenv(
        "QR_SECRET_KEY",
        os.getenv("JWT_SECRET_KEY", "clinichub-dev-secret-key-change-in-production"),
    )
    return QrGeneratorService(secret_key=secret)


@lru_cache(maxsize=1)
def get_event_dispatcher() -> BookingEventDispatcher:
    dispatcher = BookingEventDispatcher()
    dispatcher.attach(LoggingNotificationObserver())
    dispatcher.attach(EmailNotificationObserver())
    return dispatcher


@lru_cache(maxsize=1)
def get_cancellation_policy() -> CancellationPolicyStrategy:
    return StandardTwoHourCancellationPolicy()


def get_appointment_factory(
    qr_generator: IQrGenerator = Depends(get_qr_generator),
) -> AppointmentFactory:
    return AppointmentFactory(qr_generator=qr_generator)


def get_booking_service(
    patient_repo: IPatientRepository = Depends(get_patient_repo),
    time_slot_repo: ITimeSlotRepository = Depends(get_time_slot_repo),
    appointment_repo: IAppointmentRepository = Depends(get_appointment_repo),
    appointment_factory: AppointmentFactory = Depends(get_appointment_factory),
    event_dispatcher: BookingEventDispatcher = Depends(get_event_dispatcher),
    cancellation_policy: CancellationPolicyStrategy = Depends(get_cancellation_policy),
) -> BookingService:
    return BookingService(
        patient_repo=patient_repo,
        time_slot_repo=time_slot_repo,
        appointment_repo=appointment_repo,
        appointment_factory=appointment_factory,
        event_dispatcher=event_dispatcher,
        cancellation_policy=cancellation_policy,
    )


def get_patient_service(
    patient_repo: IPatientRepository = Depends(get_patient_repo),
) -> PatientService:
    return PatientService(patient_repo=patient_repo)


def get_time_slot_service(
    time_slot_repo: ITimeSlotRepository = Depends(get_time_slot_repo),
) -> TimeSlotService:
    return TimeSlotService(slot_repo=time_slot_repo)


def get_doctor_service(
    doctor_repo: IDoctorRepository = Depends(get_doctor_repo),
    time_slot_repo: ITimeSlotRepository = Depends(get_time_slot_repo),
) -> DoctorService:
    return DoctorService(
        doctor_repo=doctor_repo,
        time_slot_repo=time_slot_repo,
    )


def get_medical_record_service(
    appointment_repo: IAppointmentRepository = Depends(get_appointment_repo),
    record_repo: IMedicalRecordRepository = Depends(get_medical_record_repo),
) -> MedicalRecordService:
    return MedicalRecordService(
        appointment_repo=appointment_repo,
        record_repo=record_repo,
    )


def get_statistics_query(
    session: AsyncSession = Depends(get_db_session),
) -> PgStatisticsQuery:
    return PgStatisticsQuery(session=session)
def get_checkin_service(
    appointment_repo: IAppointmentRepository = Depends(get_appointment_repo),
    qr_generator: IQrGenerator = Depends(get_qr_generator),
) -> CheckInService:
    return CheckInService(
        appointment_repo=appointment_repo,
        qr_generator=qr_generator,
    )