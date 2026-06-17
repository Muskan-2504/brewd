"""Loyalty configuration and the append-only stamp ledger."""
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, PkMixin, TimestampMixin


class LoyaltyConfig(Base, PkMixin, TimestampMixin):
    __tablename__ = "loyalty_config"
    __table_args__ = (UniqueConstraint("tenant_id", name="uq_loyalty_config_tenant"),)

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    stamps_required: Mapped[int] = mapped_column(Integer, nullable=False, server_default="10")
    reward_description: Mapped[str] = mapped_column(
        Text, nullable=False, server_default="Free coffee"
    )


class StampLedger(Base, PkMixin):
    """Append-only: stamp balance is ``SUM(delta)``; rows are never updated."""

    __tablename__ = "stamp_ledger"
    __table_args__ = (
        Index("ix_stamp_ledger_tenant_customer", "tenant_id", "customer_id"),
    )

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    customer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("customers.id", ondelete="CASCADE"), nullable=False
    )
    entry_type: Mapped[str] = mapped_column(Text, nullable=False)  # EARN | REDEEM
    delta: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("now()"), nullable=False
    )
