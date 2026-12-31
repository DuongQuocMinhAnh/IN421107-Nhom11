"""add_indexes

Revision ID: c0597575bc8e
Revises: 3bc923650b2e
Create Date: 2026-12-31 08:46:33.301919
"""

from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "c0597575bc8e"
down_revision: Union[str, Sequence[str], None] = "3bc923650b2e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_index(
        op.f("ix_time_slots_doctor_id"), "time_slots", ["doctor_id"], unique=False
    )
    op.create_index(
        op.f("ix_time_slots_slot_date"), "time_slots", ["slot_date"], unique=False
    )
    op.create_index(
        op.f("ix_appointments_appointment_date"),
        "appointments",
        ["appointment_date"],
        unique=False,
    )
    op.create_index(
        op.f("ix_appointments_status"), "appointments", ["status"], unique=False
    )
    op.create_index(
        op.f("ix_appointments_created_at"), "appointments", ["created_at"], unique=False
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_appointments_created_at"), table_name="appointments")
    op.drop_index(op.f("ix_appointments_status"), table_name="appointments")
    op.drop_index(op.f("ix_appointments_appointment_date"), table_name="appointments")
    op.drop_index(op.f("ix_time_slots_slot_date"), table_name="time_slots")
    op.drop_index(op.f("ix_time_slots_doctor_id"), table_name="time_slots")
