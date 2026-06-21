from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app

client = TestClient(app)


def _register() -> tuple[str, str]:
    body = client.post(
        "/auth/register",
        json={"cafe_name": "Metrics Cafe", "email": "o@metrics.com", "password": "hunter2pw"},
    ).json()
    return body["access_token"], body["cafe_slug"]


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_summary_visits_and_heatmap(clean_db, monkeypatch):
    monkeypatch.setattr(settings, "scan_cooldown_seconds", 0)
    token, slug = _register()
    for _ in range(5):
        client.post(f"/scan/{slug}", json={"anon_token": "cust"})

    summary = client.get("/dashboard/summary", headers=_auth(token)).json()
    assert summary["total_customers"] == 1
    assert summary["total_visits"] == 5
    assert summary["visits_today"] == 5
    assert summary["rewards_redeemed"] == 0

    visits = client.get("/dashboard/visits", params={"days": 7}, headers=_auth(token)).json()
    assert len(visits) == 7
    assert sum(p["count"] for p in visits) == 5

    heatmap = client.get("/dashboard/heatmap", headers=_auth(token)).json()
    assert sum(c["count"] for c in heatmap) == 5


def test_dashboard_requires_auth(clean_db):
    assert client.get("/dashboard/summary").status_code == 401
