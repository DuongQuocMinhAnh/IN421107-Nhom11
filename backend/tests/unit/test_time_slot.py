"""Unit tests for the TimeSlot domain entity (Arrange - Act - Assert)."""

from datetime import date, time

import pytest

from backend.src.domain.entities.doctor import Doctor
from backend.src.domain.entities.time_slot import TimeSlot
from backend.src.domain.exceptions.domain_error import (
    DomainError,
    SlotAlreadyBookedError,
)


def test_create_time_slot_valid(sample_doctor: Doctor) -> None:
    # Arrange
    slot_date = date(2026, 12, 20)
    start_time = time(8, 0)
    end_time = time(8, 30)

    # Act
    slot = TimeSlot.create(
        doctor_id=sample_doctor.id,
        slot_date=slot_date,
        start_time=start_time,
        end_time=end_time,
    )

    # Assert
    assert slot.doctor_id == sample_doctor.id
    assert slot.slot_date == slot_date
    assert slot.start_time == start_time
    assert slot.end_time == end_time
    assert slot.is_booked is False


@pytest.mark.parametrize(
    ("start_time", "end_time"),
    [
        (time(9, 0), time(9, 0)),
        (time(10, 0), time(9, 0)),
    ],
)
def test_create_time_slot_invalid_range_raises_domain_error(
    sample_doctor: Doctor,
    start_time: time,
    end_time: time,
) -> None:
    # Arrange / Act / Assert
    with pytest.raises(DomainError):
        TimeSlot.create(
            doctor_id=sample_doctor.id,
            slot_date=date(2026, 12, 20),
            start_time=start_time,
            end_time=end_time,
        )


def test_reserve_available_slot_marks_booked(sample_time_slot: TimeSlot) -> None:
    # Arrange
    assert sample_time_slot.is_booked is False

    # Act
    sample_time_slot.reserve()

    # Assert
    assert sample_time_slot.is_booked is True


def test_reserve_already_booked_slot_raises_error(booked_time_slot: TimeSlot) -> None:
    # Arrange
    assert booked_time_slot.is_booked is True

    # Act / Assert
    with pytest.raises(SlotAlreadyBookedError):
        booked_time_slot.reserve()


def test_release_booked_slot_marks_available(booked_time_slot: TimeSlot) -> None:
    # Arrange
    assert booked_time_slot.is_booked is True

    # Act
    booked_time_slot.release()

    # Assert
    assert booked_time_slot.is_booked is False
