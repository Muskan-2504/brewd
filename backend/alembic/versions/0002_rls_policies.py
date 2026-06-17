"""row-level security policies for tenant isolation

Enables RLS on every tenant-scoped table and adds a policy that restricts both
reads (USING) and writes (WITH CHECK) to the tenant set in ``app.tenant_id``.

``FORCE ROW LEVEL SECURITY`` is critical: without it the table owner — which is
the role the application connects as — would bypass RLS entirely. With it, the
policy applies to everyone, so isolation holds even if an app query forgets its
``WHERE tenant_id`` clause.

Revision ID: 0002_rls_policies
Revises: 0001_initial
Create Date: 2026-06-11
"""
from alembic import op

revision = "0002_rls_policies"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

# Tenants is intentionally excluded: it is read during login/onboarding before
# a tenant context exists.
TABLES = ["users", "customers", "loyalty_config", "visits", "stamp_ledger", "audit_log"]


def upgrade() -> None:
    for table in TABLES:
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
        op.execute(
            f"""
            CREATE POLICY tenant_isolation ON {table}
                USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)
                WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)
            """
        )


def downgrade() -> None:
    for table in TABLES:
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation ON {table}")
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")
