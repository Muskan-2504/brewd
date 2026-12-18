"""The container start-up step: which DATABASE_URL passwords it applies."""
import pytest

from app import prestart
from app.core.config import settings


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("postgresql+psycopg://brewd_app:s3cret@db:5432/brewd", "s3cret"),
        # Supabase pooler user names carry the project ref.
        ("postgresql+psycopg://brewd_app.abcd1234:pw@pooler:5432/postgres", "pw"),
        # URL-encoded characters are decoded.
        ("postgresql+psycopg://brewd_app:p%40ss%25w0rd@db/brewd", "p@ss%w0rd"),
        # Never touch any other role, and never set an empty password.
        ("postgresql+psycopg://postgres:pw@db/postgres", None),
        ("postgresql+psycopg://brewd_app@db/brewd", None),
    ],
)
def test_app_role_password(monkeypatch, url, expected):
    monkeypatch.setattr(settings, "database_url", url)
    assert prestart.app_role_password() == expected


def test_run_migrations_false_skips_everything(monkeypatch):
    monkeypatch.setenv("RUN_MIGRATIONS", "false")
    monkeypatch.setattr(prestart.command, "upgrade", lambda *a, **k: pytest.fail("migrated"))
    assert prestart.main() == 0
