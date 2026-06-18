from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def _register_token() -> str:
    return client.post(
        "/auth/register",
        json={"cafe_name": "Cuppa", "email": "o@cuppa.com", "password": "hunter2pw"},
    ).json()["access_token"]


def test_qr_endpoint_returns_png(clean_db):
    token = _register_token()
    r = client.get("/tenant/qr", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.headers["content-type"] == "image/png"
    assert r.content.startswith(PNG_MAGIC)


def test_qr_requires_authentication(clean_db):
    assert client.get("/tenant/qr").status_code == 401
