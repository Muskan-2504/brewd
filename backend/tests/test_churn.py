from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app

client = TestClient(app)


def _register() -> tuple[str, str]:
    body = client.post(
        "/auth/register",
        json={"cafe_name": "Churny", "email": "o@churny.com", "password": "hunter2pw"},
    ).json()
    return body["access_token"], body["cafe_slug"]


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_rescore_writes_scores_and_bands(clean_db, monkeypatch):
    monkeypatch.setattr(settings, "scan_cooldown_seconds", 0)
    token, slug = _register()
    for _ in range(3):
        client.post(f"/scan/{slug}", json={"anon_token": "c1"})
    client.post(f"/scan/{slug}", json={"anon_token": "c2"})

    scored = client.post("/dashboard/rescore", headers=_auth(token)).json()
    assert scored["scored"] == 2

    churn = client.get("/dashboard/churn", headers=_auth(token)).json()
    assert len(churn) == 2
    for c in churn:
        assert 0.0 <= c["churn_score"] <= 1.0
        assert c["churn_band"] in {"low", "medium", "high"}


def test_churn_list_before_scoring_is_null(clean_db):
    token, slug = _register()
    client.post(f"/scan/{slug}", json={"anon_token": "c1"})
    churn = client.get("/dashboard/churn", headers=_auth(token)).json()
    assert len(churn) == 1
    assert churn[0]["churn_score"] is None
    assert churn[0]["churn_band"] is None


def test_rescore_requires_auth(clean_db):
    assert client.post("/dashboard/rescore").status_code == 401
