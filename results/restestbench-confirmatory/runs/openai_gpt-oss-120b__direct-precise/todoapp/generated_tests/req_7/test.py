import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def test_delete_nonexistent_todo_returns_404():
    # ---------- 1. Register a new user ----------
    email = f"test_user_{uuid.uuid4().hex}@example.com"
    password = "TestPass123!"

    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        headers={"Content-Type": "application/json"},
        timeout=5,
    )
    assert register_resp.status_code == 200, f"Register failed: {register_resp.text}"

    # ---------- 2. Login to obtain JWT ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        headers={"Content-Type": "application/json"},
        timeout=5,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not a JSON object"
    assert "accessToken" in login_json, "accessToken missing in login response"
    access_token = login_json["accessToken"]
    assert isinstance(access_token, str) and access_token, "accessToken is not a non‑empty string"

    # ---------- 3. Attempt to delete a non‑existent todo ----------
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/99999",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/json",
        },
        timeout=5,
    )
    assert delete_resp.status_code == 404, (
        f"Expected 404 Not Found when deleting non‑existent todo, got "
        f"{delete_resp.status_code}: {delete_resp.text}"
    )
