import uuid

from fastapi.testclient import TestClient

from app.core.tokens import create_access_token
from app.main import app

client = TestClient(app)

CONFIG = {"stamps_required": 8, "reward_description": "Free latte"}


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_owner_can_update_config_staff_cannot(clean_db):
    reg = client.post(
        "/auth/register",
        json={"cafe_name": "Roasters", "email": "owner@roasters.com", "password": "hunter2pw"},
    ).json()
    owner_token = reg["access_token"]
    tenant_id = client.get("/auth/me", headers=_auth(owner_token)).json()["tenant_id"]

    # A STAFF token for the same tenant must be forbidden from writing config.
    staff_token = create_access_token(uuid.uuid4(), uuid.UUID(tenant_id), "STAFF")
    forbidden = client.put("/tenant/config", json=CONFIG, headers=_auth(staff_token))
    assert forbidden.status_code == 403

    # The OWNER can.
    allowed = client.put("/tenant/config", json=CONFIG, headers=_auth(owner_token))
    assert allowed.status_code == 200
    assert allowed.json()["stamps_required"] == 8
