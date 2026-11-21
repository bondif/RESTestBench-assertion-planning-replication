```python
import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_taglist_handling():
    # ---------- Register a new user ----------
    register_payload = {
        "user": {
            "username": "taglistuser1",
            "email": "taglistuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert resp.status_code == 201, f"User registration failed: {resp.status_code} {resp.text}"
    reg_json = resp.json()
    assert "user" in reg_json, "Response missing 'user' key after registration"
    assert isinstance(reg_json["user"], dict), "'user' should be an object"

    # ---------- Login to obtain token ----------
    login_payload = {
        "user": {
            "email": "taglistuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert resp.status_code in (200, 201), f"Login failed: {resp.status_code} {resp.text}"
    login_json = resp.json()
    assert "user" in login_json and "token" in login_json["user"], "Login response missing token"
    token = login_json["user"]["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # ---------- Create article with multiple tags ----------
    article_payload = {
        "article": {
            "title": "Multi Tag Article",
            "description": "Testing multiple tags",
            "body": "Content of the article",
            "tagList": ["tag1", "tag2", "tag3"]
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert resp.status_code == 201, f"Create article
