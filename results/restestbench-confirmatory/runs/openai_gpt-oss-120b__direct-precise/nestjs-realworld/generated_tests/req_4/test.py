```python
import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_update_article_flow():
    # ---------- 1. Register user ----------
    register_payload = {
        "user": {
            "username": "updateuser1",
            "email": "updateuser1@test.com",
            "password": "pass123",
        }
    }
    r = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert r.status_code == 201, f"User registration failed: {r.status_code} {r.text}"
    reg_data = r.json()
    assert isinstance(reg_data, dict) and "user" in reg_data
    user_info = reg_data["user"]
    assert isinstance(user_info.get("email"), str)
    assert isinstance(user_info.get("username"), str)
    token = user_info.get("token")
    assert token and isinstance(token, str)

    # ---------- 2. Login (ensure token is fresh) ----------
    login_payload = {
        "user": {
            "email": "updateuser1@test.com",
            "password": "pass123",
        }
    }
    r = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert r.status_code in (200, 201), f"Login failed: {r.status_code} {r.text}"
    login_data = r.json()
    assert isinstance(login_data, dict) and "user" in login_data
    token = login_data["user"].get("token")
    assert token and isinstance(token, str)

    auth_headers = {"Authorization": f"Token {token}"}

    # ---------- 3. Create article ----------
    create_article_payload = {
        "article": {
            "title": "Original Title",
            "description": "Original description",
            "body": "Original body",
        }
    }
    r = requests.post(f"{BASE_URL}/articles", json=create_article_payload, headers=auth_headers)
    assert r.status_code == 201, f"Article creation failed: {r.status_code} {r.text}"
    article_data = r.json()
    # Unwrapped response: fields are
