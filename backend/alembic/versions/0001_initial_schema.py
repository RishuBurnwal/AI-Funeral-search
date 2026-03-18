"""Initial schema for orders and AI search queue.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-03-18 00:00:00
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


location_type_enum = sa.Enum(
    "Residence",
    "Business",
    "Funeral Home",
    "Hospital",
    "School",
    "Church",
    "Hotel",
    name="location_type",
    native_enum=False,
)

order_status_enum = sa.Enum(
    "PENDING",
    "QUEUED",
    "SEARCHING",
    "FOUND",
    "NOT_FOUND",
    name="order_status",
    native_enum=False,
)

queue_status_enum = sa.Enum(
    "PENDING",
    "PROCESSING",
    "DONE",
    "FAILED",
    name="queue_status",
    native_enum=False,
)


def upgrade() -> None:
    op.create_table(
        "orders",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("first_name", sa.String(length=100), nullable=False),
        sa.Column("last_name", sa.String(length=100), nullable=False),
        sa.Column("city", sa.String(length=120), nullable=False),
        sa.Column("state", sa.String(length=40), nullable=False),
        sa.Column("zip", sa.String(length=20), nullable=False),
        sa.Column("phone", sa.String(length=50), nullable=False),
        sa.Column("location_type", location_type_enum, nullable=False),
        sa.Column("funeral_home_name", sa.String(length=255), nullable=True),
        sa.Column("delivery_address", sa.String(length=255), nullable=True),
        sa.Column("status", order_status_enum, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "ai_search_queue",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("order_id", sa.String(length=36), nullable=False, unique=True),
        sa.Column("first_name", sa.String(length=100), nullable=False),
        sa.Column("last_name", sa.String(length=100), nullable=False),
        sa.Column("city", sa.String(length=120), nullable=False),
        sa.Column("state", sa.String(length=40), nullable=False),
        sa.Column("funeral_home_name", sa.String(length=255), nullable=True),
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("status", queue_status_enum, nullable=False),
        sa.Column("result_json", sa.JSON(), nullable=True),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("processed_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"], ondelete="CASCADE"),
    )


def downgrade() -> None:
    op.drop_table("ai_search_queue")
    op.drop_table("orders")
