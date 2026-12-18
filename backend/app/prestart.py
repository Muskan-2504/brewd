"""Container start-up step, run before the API server.

1. Apply database migrations (as the privileged admin role).
2. Give the least-privilege app role the password from ``DATABASE_URL``.

Step 2 means a deploy needs only one secret per role: whatever password you
put in ``DATABASE_URL`` becomes ``brewd_app``'s password, so there is no
separate ``ALTER ROLE`` to run by hand after the first migration.

Set ``RUN_MIGRATIONS=false`` to skip both (e.g. when running several API
instances, where migrations should run once from a release step instead).
"""
import os
import sys
from pathlib import Path

from alembic.config import Config
from psycopg import sql
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url

from alembic import command
from app.core.config import settings

BACKEND_DIR = Path(__file__).resolve().parent.parent
APP_ROLE = "brewd_app"


def app_role_password() -> str | None:
    """The password in DATABASE_URL, if it is for the brewd_app role.

    Supabase's pooler wants ``<role>.<project-ref>`` as the user name, so the
    ``.<project-ref>`` suffix is ignored when matching.
    """
    url = make_url(settings.database_url)
    if (url.username or "").split(".", 1)[0] != APP_ROLE or not url.password:
        return None
    return url.password


def sync_app_role_password() -> bool:
    password = app_role_password()
    if password is None:
        return False
    stmt = sql.SQL("ALTER ROLE {} PASSWORD {}").format(
        sql.Identifier(APP_ROLE), sql.Literal(password)
    )
    engine = create_engine(settings.database_admin_url)
    try:
        with engine.begin() as conn:
            raw = conn.connection.dbapi_connection
            with raw.cursor() as cur:
                cur.execute(stmt)
    finally:
        engine.dispose()
    return True


def main() -> int:
    if os.environ.get("RUN_MIGRATIONS", "true").lower() in {"0", "false", "no"}:
        print("prestart: RUN_MIGRATIONS is off; skipping", flush=True)
        return 0
    command.upgrade(Config(str(BACKEND_DIR / "alembic.ini")), "head")
    print("prestart: migrations at head", flush=True)
    if sync_app_role_password():
        print(f"prestart: {APP_ROLE} password set from DATABASE_URL", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
