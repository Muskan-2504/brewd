from fastapi.testclient import TestClient

from app.core import ratelimit
from app.core.config import settings
from app.main import app

client = TestClient(app)


def test_security_headers_present():
    r = client.get("/health")
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"
    assert "default-src 'none'" in r.headers["content-security-policy"]
    assert "max-age" in r.headers["strict-transport-security"]


def test_login_is_rate_limited(clean_db, monkeypatch):
    monkeypatch.setattr(settings, "rate_limit_enabled", True)
    ratelimit.reset()
    client.post(
        "/auth/register",
        json={"cafe_name": "RL", "email": "o@rl.com", "password": "hunter2pw"},
    )
    codes = [
        client.post(
            "/auth/login",
            json={"cafe_slug": "rl", "email": "o@rl.com", "password": "wrongpass1"},
        ).status_code
        for _ in range(12)
    ]
    assert codes[:10].count(429) == 0
    assert 429 in codes


def test_docs_page_csp_allows_swagger_assets():
    r = client.get("/docs")
    assert r.status_code == 200
    csp = r.headers["content-security-policy"]
    assert "https://cdn.jsdelivr.net" in csp
    assert "frame-ancestors 'none'" in csp
    # The JSON API keeps the strict policy.
    assert client.get("/health").headers["content-security-policy"].startswith(
        "default-src 'none'; frame-ancestors"
    )
