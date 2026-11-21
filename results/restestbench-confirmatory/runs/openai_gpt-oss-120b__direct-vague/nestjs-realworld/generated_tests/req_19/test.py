```python
import uuid
import time
import datetime

import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def _iso_to_dt(iso_str: str) -> datetime.datetime:
    """Convert ISO‑8601 string (with optional trailing Z) to a timezone‑aware datetime."""
    return datetime.datetime.fromisoformat(iso_str.replace("Z", "+00:00"))


def test_article_update_timestamp():
    # ---------- 1. Register a new user ----------
    username = f"user_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    password = "Password123!"

    register_resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert register_resp.status_code == 201, f"Register failed: {register_resp.text}"
    assert "user" in register_resp.json(), "Missing 'user' in registration response"

    # ---------- 2. Log in ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert login_resp.status_code in (200, 201), f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert "user" in login_json and "token" in login_json["user"], "Token missing after login"
    token = login_json["user"]["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # ---------- 3. Create an article ----------
    article_payload = {
        "article": {
            "title": "Original Title",
            "description": "Original description",
            "body": "Original body content",
            "tagList": ["pytest", "api"],
        }
    }
    create_resp = requests.post(
        f"{BASE_URL}/articles", json=article_payload, headers=auth_headers
    )
    assert create_resp.status_code == 201, f"Article creation failed: {create_resp.text}"
    created_json = create_resp.json()
    # Unwrapped response contains fields directly
    for field in ("slug", "title", "description", "body", "tagList", "created", "updated"):
        assert field in created_json, f"Missing '{field}' in create response"

    slug = created_json["slug"]
    created_ts = created_json["created"]
    updated_ts = created_json["updated"]
    assert isinstance(created_ts, str) and isinstance(updated_ts, str), "Timestamps must be strings"

    # ---------- 4. Wait a moment to ensure timestamp difference ----------
    time.sleep(1)

    # ---------- 5. Update the article ----------
    update_payload = {"article": {"title": "Updated Title"}}
    update_resp = requests.put(
        f"{BASE_URL}/articles/{slug}", json=update_payload, headers=auth_headers
    )
    assert update_resp.status_code == 200, f"
