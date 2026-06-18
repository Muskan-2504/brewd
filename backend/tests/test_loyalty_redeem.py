from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app

client = TestClient(app)


def _register(cafe="Roasters", email="o@roasters.com", pw="hunter2pw") -> tuple[str, str]:
    body = client.post(
        "/auth/register", json={"cafe_name": cafe, "email": email, "password": pw}
    ).json()
    return body["access_token"], body["cafe_slug"]


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _fill_card(slug: str, token: str, monkeypatch) -> None:
    monkeypatch.setattr(settings, "scan_cooldown_seconds", 0)
    for _ in range(10):
        client.post(f"/scan/{slug}", json={"anon_token": token})


def test_redeem_consumes_stamps_and_resets(clean_db, monkeypatch):
    jwt, slug = _register()
    _fill_card(slug, "rcust", monkeypatch)

    r = client.post("/loyalty/redeem", json={"anon_token": "rcust"}, headers=_auth(jwt))
    assert r.status_code == 200
    assert r.json()["stamps"] == 0
    assert r.json()["reward_available"] is False


def test_redeem_without_enough_stamps_is_400(clean_db):
    jwt, slug = _register()
    client.post(f"/scan/{slug}", json={"anon_token": "rcust"})  # only 1 stamp
    r = client.post("/loyalty/redeem", json={"anon_token": "rcust"}, headers=_auth(jwt))
    assert r.status_code == 400


def test_redeem_unknown_customer_is_404(clean_db):
    jwt, _ = _register()
    r = client.post("/loyalty/redeem", json={"anon_token": "ghost"}, headers=_auth(jwt))
    assert r.status_code == 404


def test_redeem_requires_authentication(clean_db):
    _register()
    assert client.post("/loyalty/redeem", json={"anon_token": "rcust"}).status_code == 401
