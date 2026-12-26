"""Unit tests for CancellationPolicyStrategy (Arrange - Act - Assert)."""

from datetime import datetime, timedelta

import pytest

from backend.src.domain.services.cancellation_policy import (
    CancellationPolicyStrategy,
    StandardTwoHourCancellationPolicy,
)


def test_standard_policy_implements_strategy_interface() -> None:
    # Arrange / Act
    policy = StandardTwoHourCancellationPolicy()

    # Assert
    assert isinstance(policy, CancellationPolicyStrategy)


@pytest.mark.parametrize(
    "minutes_before, expected_late",
    [
        (180, False),  # 3 hours before -> valid
        (120, False),  # exactly 2 hours before -> valid
        (119, True),   # 1h59m before -> late
        (30, True),    # 30 minutes before -> late
        (0, True),     # at slot start -> late
        (-15, True),   # after slot start -> late
    ],
)
def test_standard_two_hour_cancellation_policy(
    minutes_before: int,
    expected_late: bool,
) -> None:
    # Arrange
    policy = StandardTwoHourCancellationPolicy()
    slot_start = datetime(2026, 12, 20, 10, 0)
    cancelled_at = slot_start - timedelta(minutes=minutes_before)

    # Act
    result = policy.is_late_cancellation(cancelled_at, slot_start)

    # Assert
    assert result is expected_late


def test_custom_threshold_hours_is_respected() -> None:
    # Arrange
    policy = StandardTwoHourCancellationPolicy(threshold_hours=4)
    slot_start = datetime(2026, 12, 20, 14, 0)
    cancelled_at = slot_start - timedelta(hours=3)

    # Act
    result = policy.is_late_cancellation(cancelled_at, slot_start)

    # Assert
    assert result is True


@pytest.mark.parametrize("invalid_hours", [0, -1, -5])
def test_invalid_threshold_hours_raises_value_error(invalid_hours: int) -> None:
    # Arrange / Act / Assert
    with pytest.raises(ValueError):
        StandardTwoHourCancellationPolicy(threshold_hours=invalid_hours)
