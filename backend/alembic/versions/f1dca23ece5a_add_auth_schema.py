"""add_auth_schema

Revision ID: f1dca23ece5a
Revises: c0597575bc8e
Create Date: 2026-12-31 11:47:49.274026
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "f1dca23ece5a"
down_revision: Union[str, Sequence[str], None] = "c0597575bc8e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema: add password_hash, role, and refresh_tokens table."""
    op.create_table(
        "refresh_tokens",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("token_hash", sa.String(length=255), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("is_revoked", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_hash"),
    )
    op.create_index(
        op.f("ix_refresh_tokens_user_id"),
        "refresh_tokens",
        ["user_id"],
        unique=False,
    )
    op.add_column(
        "doctors",
        sa.Column(
            "password_hash",
            sa.String(length=255),
            server_default="",
            nullable=False,
        ),
    )
    op.add_column(
        "doctors",
        sa.Column(
            "role",
            sa.String(length=20),
            server_default="Doctor",
            nullable=False,
        ),
    )
    op.add_column(
        "patients",
        sa.Column(
            "password_hash",
            sa.String(length=255),
            server_default="",
            nullable=False,
        ),
    )
    op.add_column(
        "patients",
        sa.Column(
            "role",
            sa.String(length=20),
            server_default="Patient",
            nullable=False,
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("patients", "role")
    op.drop_column("patients", "password_hash")
    op.drop_column("doctors", "role")
    op.drop_column("doctors", "password_hash")
    op.drop_index(op.f("ix_refresh_tokens_user_id"), table_name="refresh_tokens")
    op.drop_table("refresh_tokens")
