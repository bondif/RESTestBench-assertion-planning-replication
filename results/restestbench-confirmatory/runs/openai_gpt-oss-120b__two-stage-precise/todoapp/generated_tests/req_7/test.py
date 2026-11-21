import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_delete_nonexistent_todo_returns_404():
    # ---------- Register ----------
    register_url = f"{BASE_URL}/users/register"
    # Use a random email to avoid collisions with existing users
    email = f"user_{uuid.uuid4().hex}@example.com"
    password = "TestPassword123!"
    register_payload = {"email": email, "password": password}

    register_resp = requests.post(register_url, json=register_payload)
    # Assertion: registration succeeded (HTTP 200)
    assert register_resp.status_code == 200

    # ---------- Login ----------
    login_url = f"{BASE_URL}/users/login"
    login_payload = {"email": email, "password": password}

    login_resp = requests.post(login_url, json=login_payload)
    # Assertion: login succeeded (HTTP 200)
    assert login_resp.status_code == 200

    # The response body must contain an access token
    login_json = login_resp.json()
    assert "accessToken" in login_json
    access_token = login_json["accessToken"]
    assert isinstance(access_token, str) and access_token

    # ---------- Delete non‑existent todo ----------
    delete_url = f"{BASE_URL}/todos/99999"
    headers = {"Authorization": f"Bearer {access_token}"}

    delete_resp = requests.delete(delete_url, headers=headers)
    # Assertion: deleting a non‑existent todo returns 404 Not Found
    assert delete_resp.status_code == 404
