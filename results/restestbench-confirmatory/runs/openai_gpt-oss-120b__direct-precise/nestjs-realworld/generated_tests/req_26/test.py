```python
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_multiple_comments_persistence():
    # ---------- Register user ----------
    register_payload = {
        "user": {
            "username": "multicommentuser1",
            "email": "multicommentuser1@test.com",
            "password": "pass123",
        }
    }
    r = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert r.status_code == 201, f"Register failed: {r.status_code} {r.text}"
    reg_json = r.json()
    assert "user" in reg_json, "Missing 'user' key in register response"
    assert "token" in reg_json["user"], "Missing token after registration"
    token = reg_json["user"]["token"]

    # ---------- Login (ensure token is fresh) ----------
    login_payload = {
        "user": {
            "email": "multicommentuser1@test.com",
            "password": "pass123",
        }
    }
    r = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert r.status_code in (200, 201), f"Login failed: {r.status_code} {r.text}"
    login_json = r.json()
    assert "user" in login_json and "token" in login_json["user"], "Login response malformed"
    token = login_json["user"]["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # ---------- Create article ----------
    article_payload = {
        "article": {
            "
