"""Database engine, session, and tenant-scoped session helper.

The `tenant_session` context manager opens a transaction and sets
`app.tenant_id`, which the PostgreSQL Row-Level Security policies read via
`current_setting('app.tenant_id')`. This guarantees tenant isolation at the
database layer, independent of any application-level WHERE clause.
"""
import uuid
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@contextmanager
def tenant_session(tenant_id: "str | uuid.UUID") -> Iterator[Session]:
    """Yield a session bound to a single tenant via Postgres RLS.

    Runs ``set_config('app.tenant_id', ..., is_local=true)`` so the value is
    scoped to this transaction (like ``SET LOCAL``) and the RLS policies can
    read it via ``current_setting('app.tenant_id')``. Using ``set_config``
    instead of ``SET LOCAL`` lets us pass the tenant id as a bound parameter.
    """
    session = SessionLocal()
    try:
        session.execute(
            text("SELECT set_config('app.tenant_id', :tid, true)"),
            {"tid": str(tenant_id)},
        )
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
