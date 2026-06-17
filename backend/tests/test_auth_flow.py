from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _register(cafe="Bean There", email="owner@bean.com", pw="hunter2pw"):
    return client.post(
        "/auth/register", json={"cafe_name": cafe, "email": email, "password": pw}
    )


def test_register_returns_token_and_slug(clean_db):
    r = _register()
    assert r.status_code == 201
    body = r.json()
    assert body["access_token"]
    assert body["cafe_slug"] == "bean-there"


def test_register_login_me_roundtrip(clean_db):
    token = _register().json()["access_token"]

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["role"] == "OWNER"

    login = client.post(
        "/auth/login",
        json={"cafe_slug": "bean-there", "email": "owner@bean.com", "password": "hunter2pw"},
    )
    assert login.status_code == 200
    assert login.json()["access_token"]


def test_login_with_wrong_password_is_401(clean_db):
    _register()
    r = client.post(
        "/auth/login",
        json={"cafe_slug": "bean-there", "email": "owner@bean.com", "password": "wrongpass1"},
    )
    assert r.status_code == 401


def test_me_without_token_is_401(clean_db):
    assert client.get("/auth/me").status_code == 401
