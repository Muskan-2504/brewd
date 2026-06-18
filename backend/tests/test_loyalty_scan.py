from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app

client = TestClient(app)


def _register(cafe="Bean There", email="o@bean.com", pw="hunter2pw") -> str:
    body = client.post(
        "/auth/register", json={"cafe_name": cafe, "email": email, "password": pw}
    ).json()
    return body["cafe_slug"]


def test_first_scan_creates_card_and_earns_a_stamp(clean_db):
    slug = _register()
    r = client.post(f"/scan/{slug}", json={"anon_token": "cust-1"})
    assert r.status_code == 200
    body = r.json()
    assert body["stamps"] == 1
    assert body["stamps_required"] == 10
    assert body["earned"] is True
    assert body["reward_available"] is False


def test_repeat_scan_within_cooldown_does_not_earn(clean_db):
    slug = _register()
    client.post(f"/scan/{slug}", json={"anon_token": "c"})
    again = client.post(f"/scan/{slug}", json={"anon_token": "c"}).json()
    assert again["stamps"] == 1
    assert again["earned"] is False


def test_scanning_to_target_makes_reward_available(clean_db, monkeypatch):
    monkeypatch.setattr(settings, "scan_cooldown_seconds", 0)
    slug = _register()
    last = None
    for _ in range(10):
        last = client.post(f"/scan/{slug}", json={"anon_token": "loyal"}).json()
    assert last["stamps"] == 10
    assert last["reward_available"] is True


def test_card_view_reflects_state_and_404s_for_unknown_token(clean_db):
    slug = _register()
    assert client.get(f"/scan/{slug}/card", params={"anon_token": "ghost"}).status_code == 404
    client.post(f"/scan/{slug}", json={"anon_token": "x"})
    card = client.get(f"/scan/{slug}/card", params={"anon_token": "x"})
    assert card.status_code == 200
    assert card.json()["stamps"] == 1


def test_scan_unknown_cafe_is_404(clean_db):
    assert client.post("/scan/no-such-cafe", json={"anon_token": "x"}).status_code == 404
