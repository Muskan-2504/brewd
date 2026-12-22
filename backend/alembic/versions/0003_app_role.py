"""least-privilege application role for RLS

Separation of duties: migrations run as the privileged bootstrap role (the
table owner), while the application connects as ``brewd_app`` — a
``NOSUPERUSER NOBYPASSRLS`` role that owns nothing, so Row-Level Security
actually applies to it. (A superuser bypasses RLS even with FORCE enabled,
which is exactly the trap this avoids.)

The role's password is the one in ``DATABASE_URL`` when that URL is for
``brewd_app`` (so a fresh production database gets the real password, and
hosts such as Neon that reject weak passwords accept it); otherwise it falls
back to the local/CI dev password.

Revision ID: 0003_app_role
Revises: 0002_rls_policies
Create Date: 2026-06-11
"""
from psycopg import sql

from alembic import op
from app.prestart import app_role_password

revision = "0003_app_role"
down_revision = "0002_rls_policies"
branch_labels = None
depends_on = None

APP_ROLE = "brewd_app"
DEV_PASSWORD = "brewd"  # noqa: S105 - local/CI fallback only
GRANTS = "SELECT, INSERT, UPDATE, DELETE, TRUNCATE"


def upgrade() -> None:
    op.execute(
        f"""
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = '{APP_ROLE}') THEN
                CREATE ROLE {APP_ROLE} LOGIN
                    NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE;
            END IF;
        END
        $$;
        """
    )
    # Set the password as a properly quoted literal (DDL takes no bind params).
    raw = op.get_bind().connection.dbapi_connection
    password = app_role_password() or DEV_PASSWORD
    with raw.cursor() as cur:
        cur.execute(
            sql.SQL("ALTER ROLE {} PASSWORD {}").format(
                sql.Identifier(APP_ROLE), sql.Literal(password)
            )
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
