"""least-privilege application role for RLS

Separation of duties: migrations run as the privileged bootstrap role (the
table owner), while the application connects as ``brewd_app`` — a
``NOSUPERUSER NOBYPASSRLS`` role that owns nothing, so Row-Level Security
actually applies to it. (A superuser bypasses RLS even with FORCE enabled,
which is exactly the trap this avoids.)

The dev password here is for local/CI only; production provisions this role
and its password out-of-band.

Revision ID: 0003_app_role
Revises: 0002_rls_policies
Create Date: 2026-06-11
"""
from alembic import op

revision = "0003_app_role"
down_revision = "0002_rls_policies"
branch_labels = None
depends_on = None

APP_ROLE = "brewd_app"
APP_PASSWORD = "brewd"  # noqa: S105 - dev/CI only; prod sets this out-of-band
GRANTS = "SELECT, INSERT, UPDATE, DELETE, TRUNCATE"


def upgrade() -> None:
    op.execute(
        f"""
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = '{APP_ROLE}') THEN
                CREATE ROLE {APP_ROLE} LOGIN PASSWORD '{APP_PASSWORD}'
                    NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE;
            END IF;
        END
        $$;
        """
    )
    op.execute(f"GRANT USAGE ON SCHEMA public TO {APP_ROLE}")
    op.execute(f"GRANT {GRANTS} ON ALL TABLES IN SCHEMA public TO {APP_ROLE}")
    op.execute(
        f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT {GRANTS} ON TABLES TO {APP_ROLE}"
    )


def downgrade() -> None:
    op.execute(f"ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON TABLES FROM {APP_ROLE}")
    op.execute(f"REVOKE ALL ON ALL TABLES IN SCHEMA public FROM {APP_ROLE}")
    op.execute(f"REVOKE USAGE ON SCHEMA public FROM {APP_ROLE}")
    op.execute(f"DROP ROLE IF EXISTS {APP_ROLE}")
