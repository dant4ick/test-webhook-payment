"""initial schema

Revision ID: 20260328_0001
Revises:
Create Date: 2026-03-28 00:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260328_0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


payment_status_enum = sa.Enum(
    "PENDING",
    "SUCCEEDED",
    "FAILED",
    name="paymentstatusenum",
)
outbox_status_enum = sa.Enum(
    "PENDING",
    "SENT",
    "FAILED",
    name="outboxstatusenum",
)
currency_enum = sa.Enum(
    "RUB",
    "USD",
    "EUR",
    "GBP",
    name="currencyenum",
)


def upgrade() -> None:
    op.create_table(
        "payments",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("amount", sa.Float(), nullable=False),
        sa.Column("currency", currency_enum, nullable=False),
        sa.Column("description", sa.String(), nullable=False),
        sa.Column("meta", sa.JSON(), nullable=False),
        sa.Column(
            "status",
            payment_status_enum,
            nullable=False,
            server_default=sa.text("'PENDING'"),
        ),
        sa.Column(
            "webhook_url",
            sa.String(),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "outbox",
        sa.Column("payment_id", sa.Integer(), nullable=False),
        sa.Column("idempotency_key", sa.String(), nullable=False),
        sa.Column(
            "state",
            outbox_status_enum,
            nullable=False,
            server_default=sa.text("'PENDING'"),
        ),
        sa.ForeignKeyConstraint(["payment_id"], ["payments.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("payment_id"),
        sa.UniqueConstraint("idempotency_key"),
    )


def downgrade() -> None:
    op.drop_table("outbox")
    op.drop_table("payments")

    bind = op.get_bind()
    payment_status_enum.drop(bind, checkfirst=True)
    outbox_status_enum.drop(bind, checkfirst=True)
    currency_enum.drop(bind, checkfirst=True)
