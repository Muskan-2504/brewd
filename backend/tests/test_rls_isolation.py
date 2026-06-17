"""The security centrepiece: prove that PostgreSQL Row-Level Security isolates
tenants at the database layer — independent of any application WHERE clause.
"""
import uuid

import pytest
from sqlalchemy import select
from sqlalchemy.exc import DBAPIError

from app.core.db import SessionLocal, tenant_session
from app.models import Customer, Tenant


def _make_two_tenants() -> tuple[uuid.UUID, uuid.UUID]:
    # The tenants table is not RLS-scoped, so a plain session may create them.
    with SessionLocal() as s:
        a = Tenant(slug="cafe-a", name="Cafe A")
        b = Tenant(slug="cafe-b", name="Cafe B")
        s.add_all([a, b])
        s.commit()
        return a.id, b.id


def test_rls_blocks_cross_tenant_reads(clean_db):
    a_id, b_id = _make_two_tenants()

    with tenant_session(a_id) as s:
        s.add(Customer(tenant_id=a_id, anon_token="tok-a"))
    with tenant_session(b_id) as s:
        s.add(Customer(tenant_id=b_id, anon_token="tok-b"))

    # Note: the query has NO WHERE clause. Isolation is enforced by Postgres.
    with tenant_session(a_id) as s:
        rows = s.execute(select(Customer)).scalars().all()
    assert len(rows) == 1
    assert rows[0].tenant_id == a_id

    with tenant_session(b_id) as s:
        rows = s.execute(select(Customer)).scalars().all()
    assert len(rows) == 1
    assert rows[0].tenant_id == b_id


def test_rls_with_check_blocks_cross_tenant_insert(clean_db):
    a_id, b_id = _make_two_tenants()

    # Under tenant A's context, writing a row owned by tenant B is rejected by
    # the policy's WITH CHECK clause.
    with pytest.raises(DBAPIError) as exc:
        with tenant_session(a_id) as s:
            s.add(Customer(tenant_id=b_id, anon_token="evil"))
            s.flush()
    assert "row-level security" in str(exc.value).lower()


def test_no_tenant_context_sees_no_rows(clean_db):
    a_id, _ = _make_two_tenants()
    with tenant_session(a_id) as s:
        s.add(Customer(tenant_id=a_id, anon_token="tok-a"))

    # With app.tenant_id unset, current_setting(...) is NULL → deny by default.
    with SessionLocal() as s:
        rows = s.execute(select(Customer)).scalars().all()
    assert rows == []
