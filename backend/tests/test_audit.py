from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.db import tenant_session
from app.main import app
from app.models import AuditLog

client = TestClient(app)


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_privileged_actions_are_audited(clean_db):
    reg = client.post(
        "/auth/register",
        json={"cafe_name": "Cuppa", "email": "owner@cuppa.com", "password": "hunter2pw"},
    ).json()
    token = reg["access_token"]
    tenant_id = client.get("/auth/me", headers=_auth(token)).json()["tenant_id"]

    client.post(
        "/auth/login",
        json={"cafe_slug": "cuppa", "email": "owner@cuppa.com", "password": "hunter2pw"},
    )
    client.put(
        "/tenant/config",
        json={"stamps_required": 9, "reward_description": "Free muffin"},
        headers=_auth(token),
    )

    with tenant_session(tenant_id) as s:
        actions = set(s.execute(select(AuditLog.action)).scalars().all())

    assert {"tenant.created", "user.login", "config.updated"} <= actions
