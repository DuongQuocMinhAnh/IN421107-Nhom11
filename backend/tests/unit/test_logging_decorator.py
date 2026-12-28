"""Unit tests for LoggingRepositoryDecorator (Arrange - Act - Assert)."""

import asyncio
from datetime import date
import logging
from uuid import UUID

import pytest

from src.application.decorators.logging_repository_decorator import (
    LoggingRepositoryDecorator,
)
from src.application.interfaces.repositories import (
    IPatientRepository,
    ITimeSlotRepository,
)
from src.domain.entities.patient import Patient
from src.domain.entities.time_slot import TimeSlot


class InMemoryPatientRepository(IPatientRepository):
    def __init__(self) -> None:
        self._items: dict[UUID, Patient] = {}
        self.label: str = "in-memory-patients"

    async def get_by_id(self, patient_id: UUID) -> Patient | None:
        return self._items.get(patient_id)

    async def get_by_email(self, email: str) -> Patient | None:
        return next((p for p in self._items.values() if p.email == email), None)

    async def save(self, patient: Patient) -> Patient:
        self._items[patient.id] = patient
        return patient


class FailingTimeSlotRepository(ITimeSlotRepository):
    async def get_by_id(self, time_slot_id: UUID) -> TimeSlot | None:
        raise RuntimeError("Database connection lost")

    async def list_available_by_doctor(
        self, doctor_id: UUID, slot_date: date
    ) -> list[TimeSlot]:
        return []

    async def save(self, time_slot: TimeSlot) -> TimeSlot:
        return time_slot


def test_decorator_forwards_calls_and_logs_info(
    sample_patient: Patient,
    caplog: pytest.LogCaptureFixture,
) -> None:
    # Arrange
    repo = InMemoryPatientRepository()
    logger = logging.getLogger("test.patient_repo")
    decorated = LoggingRepositoryDecorator(repository=repo, logger=logger)

    # Act
    async def _run() -> tuple[Patient, Patient | None]:
        saved_patient = await decorated.save(sample_patient)
        loaded_patient = await decorated.get_by_id(sample_patient.id)
        return saved_patient, loaded_patient

    with caplog.at_level(logging.INFO, logger="test.patient_repo"):
        saved, loaded = asyncio.run(_run())

    # Assert
    assert decorated.wrapped_repository is repo
    assert decorated.label == "in-memory-patients"
    assert saved == sample_patient
    assert loaded == sample_patient
    assert any(
        "InMemoryPatientRepository.save completed in" in rec.message
        and "ms" in rec.message
        for rec in caplog.records
    )
    assert any(
        "InMemoryPatientRepository.get_by_id completed in" in rec.message
        and "ms" in rec.message
        for rec in caplog.records
    )


def test_decorator_logs_error_and_reraises_exception(
    sample_time_slot: TimeSlot,
    caplog: pytest.LogCaptureFixture,
) -> None:
    # Arrange
    repo = FailingTimeSlotRepository()
    logger = logging.getLogger("test.time_slot_repo")
    decorated = LoggingRepositoryDecorator(repository=repo, logger=logger)

    # Act / Assert
    with caplog.at_level(logging.ERROR, logger="test.time_slot_repo"):
        with pytest.raises(RuntimeError, match="Database connection lost"):
            asyncio.run(decorated.get_by_id(sample_time_slot.id))

    assert any(
        "FailingTimeSlotRepository.get_by_id failed after" in rec.message
        and "Database connection lost" in rec.message
        for rec in caplog.records
    )
