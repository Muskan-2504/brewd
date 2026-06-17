"""SQLAlchemy models. Importing this package registers every table on
``Base.metadata`` so Alembic and the test harness can see the full schema.
"""
from app.models.audit import AuditLog
from app.models.base import Base
from app.models.customer import Customer
from app.models.loyalty import LoyaltyConfig, StampLedger
from app.models.tenant import Tenant
from app.models.user import User
from app.models.visit import Visit

__all__ = [
    "Base",
    "Tenant",
    "User",
    "Customer",
    "LoyaltyConfig",
    "StampLedger",
    "Visit",
    "AuditLog",
]
