"""Shared test fixtures.

Tests run against a real PostgreSQL instance (Testcontainers-style) because
Row-Level Security cannot be exercised on SQLite. Locally: ``docker compose up
-d db``. In CI: a Postgres service container.
"""
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic.config import Config
from sqlalchemy import text

from alembic import command
from app.core.config import settings
from app.core.db import engine

BACKEND_DIR = Path(__file__).resolve().parent.parent
_TABLES = "tenants, users, customers, loyalty_config, visits, stamp_ledger, audit_log"

# Rate limiting is global/in-memory; disable it so cross-test request volume
# doesn't trip limits. The dedicated rate-limit test re-enables it.
settings.rate_limit_enabled = False


@pytest.fixture(scope="session", autouse=True)
def _migrate() -> None:
    """Bring the database up to head once per test session (idempotent)."""
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    command.upgrade(cfg, "head")


@pytest.fixture
def clean_db() -> Iterator[None]:
    """Give each test a clean slate. TRUNCATE runs as the table owner and is a
    table-level operation, so it is not subject to RLS row policies."""
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE {_TABLES} RESTART IDENTITY CASCADE"))
    yield
