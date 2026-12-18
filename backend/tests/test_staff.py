"""Staff management, password changes, and immediate revocation."""
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.db import tenant_session
from app.main import app
from app.models import AuditLog

client = TestClient(app)


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _register(name: str = "Staffed", email: str = "owner@staffed.com") -> tuple[str, str]:
    r = client.post(
        "/auth/register", json={"cafe_name": name, "email": email, "password": "hunter2pw"}
    ).json()
    return r["access_token"], r["cafe_slug"]


def _login(slug: str, email: str, password: str):
    return client.post(
        "/auth/login", json={"cafe_slug": slug, "email": email, "password": password}
    )


def test_owner_adds_staff_who_can_log_in_as_staff(clean_db):
    owner, slug = _register()
    r = client.post(
        "/tenant/staff",
        json={"email": "barista@staffed.com", "password": "latteart1"},
        headers=_auth(owner),
    )
    assert r.status_code == 201
    assert r.json()["role"] == "STAFF"

    login = _login(slug, "barista@staffed.com", "latteart1")
    assert login.status_code == 200
    me = client.get("/auth/me", headers=_auth(login.json()["access_token"])).json()
    assert me["role"] == "STAFF"

    listed = client.get("/tenant/staff", headers=_auth(owner)).json()
    assert {u["email"] for u in listed} == {"owner@staffed.com", "barista@staffed.com"}

    tenant_id = client.get("/auth/me", headers=_auth(owner)).json()["tenant_id"]
    with tenant_session(tenant_id) as s:
        actions = s.execute(select(AuditLog.action)).scalars().all()
    assert "staff.added" in actions


def test_duplicate_staff_email_conflicts(clean_db):
    owner, _ = _register()
    body = {"email": "dup@staffed.com", "password": "latteart1"}
    assert client.post("/tenant/staff", json=body, headers=_auth(owner)).status_code == 201
    assert client.post("/tenant/staff", json=body, headers=_auth(owner)).status_code == 409


def test_staff_cannot_manage_staff(clean_db):
    owner, slug = _register()
    client.post(
        "/tenant/staff",
        json={"email": "b@staffed.com", "password": "latteart1"},
        headers=_auth(owner),
    )
    staff = _login(slug, "b@staffed.com", "latteart1").json()["access_token"]
    assert client.get("/tenant/staff", headers=_auth(staff)).status_code == 403
    r = client.post(
        "/tenant/staff",
        json={"email": "c@staffed.com", "password": "latteart1"},
        headers=_auth(staff),
    )
    assert r.status_code == 403


def test_removed_staff_lose_access_immediately(clean_db):
    owner, slug = _register()
    sid = client.post(
        "/tenant/staff",
        json={"email": "gone@staffed.com", "password": "latteart1"},
        headers=_auth(owner),
    ).json()["id"]
    staff = _login(slug, "gone@staffed.com", "latteart1").json()["access_token"]
    assert client.get("/dashboard/summary", headers=_auth(staff)).status_code == 200

    assert client.delete(f"/tenant/staff/{sid}", headers=_auth(owner)).status_code == 204
    # The token has not expired, but the account is gone.
    assert client.get("/dashboard/summary", headers=_auth(staff)).status_code == 401
    assert _login(slug, "gone@staffed.com", "latteart1").status_code == 401


def test_owner_account_cannot_be_removed_via_staff_api(clean_db):
    owner, _ = _register()
    owner_id = client.get("/auth/me", headers=_auth(owner)).json()["user_id"]
    assert client.delete(f"/tenant/staff/{owner_id}", headers=_auth(owner)).status_code == 404


def test_owner_cannot_touch_another_cafes_staff(clean_db):
    owner_a, _ = _register("Cafe A", "a@a.com")
    owner_b, _ = _register("Cafe B", "b@b.com")
    sid = client.post(
        "/tenant/staff",
        json={"email": "s@a.com", "password": "latteart1"},
        headers=_auth(owner_a),
    ).json()["id"]
    # RLS hides café A's staff from café B entirely.
    assert client.delete(f"/tenant/staff/{sid}", headers=_auth(owner_b)).status_code == 404
    assert all(u["id"] != sid for u in client.get("/tenant/staff", headers=_auth(owner_b)).json())


def test_owner_resets_staff_password(clean_db):
    owner, slug = _register()
    sid = client.post(
        "/tenant/staff",
        json={"email": "forgot@staffed.com", "password": "latteart1"},
        headers=_auth(owner),
    ).json()["id"]
    r = client.post(
        f"/tenant/staff/{sid}/password",
        json={"new_password": "flatwhite2"},
        headers=_auth(owner),
    )
    assert r.status_code == 204
    assert _login(slug, "forgot@staffed.com", "latteart1").status_code == 401
    assert _login(slug, "forgot@staffed.com", "flatwhite2").status_code == 200


def test_change_own_password(clean_db):
    owner, slug = _register()
    wrong = client.post(
        "/auth/change-password",
        json={"current_password": "nope-nope", "new_password": "espresso99"},
        headers=_auth(owner),
    )
    assert wrong.status_code == 400

    ok = client.post(
        "/auth/change-password",
        json={"current_password": "hunter2pw", "new_password": "espresso99"},
        headers=_auth(owner),
    )
    assert ok.status_code == 204
    assert _login(slug, "owner@staffed.com", "hunter2pw").status_code == 401
    assert _login(slug, "owner@staffed.com", "espresso99").status_code == 200
