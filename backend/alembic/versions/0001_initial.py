"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-06-11
"""
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def _uuid_pk() -> sa.Column:
    return sa.Column(
        "id",
        postgresql.UUID(as_uuid=True),
        server_default=sa.text("gen_random_uuid()"),
        primary_key=True,
    )


def _tenant_fk() -> sa.Column:
    return sa.Column(
        "tenant_id",
        postgresql.UUID(as_uuid=True),
        sa.ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
    )


def _created_at() -> sa.Column:
    return sa.Column(
        "created_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("now()"),
        nullable=False,
    )


def upgrade() -> None:
    op.create_table(
        "tenants",
        _uuid_pk(),
        sa.Column("slug", sa.Text(), nullable=False, unique=True),
        sa.Column("name", sa.Text(), nullable=False),
        _created_at(),
    )

    op.create_table(
        "users",
        _uuid_pk(),
        _tenant_fk(),
        sa.Column("email", sa.Text(), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("role", sa.Text(), nullable=False, server_default="STAFF"),
        _created_at(),
        sa.UniqueConstraint("tenant_id", "email", name="uq_users_tenant_email"),
    )

    op.create_table(
        "customers",
        _uuid_pk(),
        _tenant_fk(),
        sa.Column("anon_token", sa.Text(), nullable=False),
        sa.Column(
            "first_seen_at", sa.DateTime(timezone=True), server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "last_seen_at", sa.DateTime(timezone=True), server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("total_visits", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("churn_score", sa.Float(), nullable=True),
        sa.Column("churn_band", sa.Text(), nullable=True),
        _created_at(),
        sa.UniqueConstraint("tenant_id", "anon_token", name="uq_customers_tenant_token"),
    )

    op.create_table(
        "loyalty_config",
        _uuid_pk(),
        _tenant_fk(),
        sa.Column("stamps_required", sa.Integer(), nullable=False, server_default="10"),
        sa.Column(
            "reward_description", sa.Text(), nullable=False, server_default="Free coffee"
        ),
        _created_at(),
        sa.UniqueConstraint("tenant_id", name="uq_loyalty_config_tenant"),
    )

    op.create_table(
        "visits",
        _uuid_pk(),
        _tenant_fk(),
        sa.Column(
            "customer_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("customers.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "occurred_at", sa.DateTime(timezone=True), server_default=sa.text("now()"),
            nullable=False,
        ),
        _created_at(),
    )
    op.create_index("ix_visits_tenant_occurred", "visits", ["tenant_id", "occurred_at"])

    op.create_table(
        "stamp_ledger",
        _uuid_pk(),
        _tenant_fk(),
        sa.Column(
            "customer_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("customers.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("entry_type", sa.Text(), nullable=False),
        sa.Column("delta", sa.Integer(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_stamp_ledger_tenant_customer", "stamp_ledger", ["tenant_id", "customer_id"]
    )

    op.create_table(
        "audit_log",
        _uuid_pk(),
        _tenant_fk(),
        sa.Column("actor_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("action", sa.Text(), nullable=False),
        sa.Column("detail", postgresql.JSONB(), nullable=True),
        sa.Column("ip", postgresql.INET(), nullable=True),
        _created_at(),
    )
    op.create_index("ix_audit_log_tenant_id", "audit_log", ["tenant_id"])


def downgrade() -> None:
    op.drop_table("audit_log")
    op.drop_table("stamp_ledger")
    op.drop_table("visits")
    op.drop_table("loyalty_config")
    op.drop_table("customers")
    op.drop_table("users")
    op.drop_table("tenants")
