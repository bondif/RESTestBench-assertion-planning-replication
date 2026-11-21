import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _random_user():
    """Generate a unique but valid user payload."""
    unique_id = uuid.uuid4().hex
    return {
        "email": f"user_{unique_id}@example.com",
        "password": "TestPassword123!"
    }


def test_get_nonexistent_todo_returns_404():
    # ----- Register a new user -------------------------------------------------
    user_payload = _random_user()
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json=user_payload,
        timeout=5,
    )
    # Assertion: registration succeeded (HTTP 200)
    assert register_resp.status_code == 200

    # ----- Login to obtain an access token ------------------------------------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json=user_payload,
        timeout=5,
    )
    # Assertion: login succeeded (HTTP 200)
    assert login_resp.status_code == 200

    login_json = login_resp.json()
    # Assertion: response contains an access token
    assert "accessToken" in login_json
    token = login_json["accessToken"]

    # ----- Attempt to fetch a non‑existent todo --------------------------------
    headers = {"Authorization": f"Bearer {token}"}
    get_resp = requests.get(
        f"{BASE_URL}/todos/99999",
        headers=headers,
        timeout=5,
    )
    # Assertion: the todo is not found (HTTP 404)
    assert get_resp.status_code == 404
