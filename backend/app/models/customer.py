"""Anonymous customer identity — tenant-scoped, RLS enforced. Zero PII."""
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, PkMixin, TimestampMixin


class Customer(Base, PkMixin, TimestampMixin):
    __tablename__ = "customers"
    __table_args__ = (
        UniqueConstraint("tenant_id", "anon_token", name="uq_customers_tenant_token"),
    )

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    # Opaque, client-generated token persisted in the browser. Not PII.
    anon_token: Mapped[str] = mapped_column(Text, nullable=False)
    first_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("now()"), nullable=False
    )
    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("now()"), nullable=False
    )
    total_visits: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    # Written by the ML scoring job (Section 5).
    churn_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    churn_band: Mapped[str | None] = mapped_column(Text, nullable=True)  # low | medium | high
