import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_login_and_fetch_nonexistent_item():
    # ---------- Register a new user ----------
    email = f"user_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=10,
    )
    assert signup_resp.status_code == 200, "User registration should succeed"
    signup_json = signup_resp.json()
    # Planned assertion: response contains the created user's email and id
    assert signup_json.get("email") == email, "Returned email should match the one sent"
    assert isinstance(signup_json.get("id"), str) and signup_json.get("id"), "Returned id should be a non‑empty string"

    # ---------- Log in to obtain an access token ----------
    login_data = {
        "username": email,
        "password": password,
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data,
        timeout=10,
    )
    assert login_resp.status_code == 200, "Login should succeed"
    login_json = login_resp.json()
    # Planned assertion: response contains an access_token
    assert "access_token" in login_json and isinstance(login_json["access_token"], str), "Access token must be present"

    token = login_json["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # ---------- Attempt to read a non‑existent item ----------
    non_existent_id = str(uuid.uuid4())
    item_resp = requests.get(
        f"{BASE_URL}/api/v1/items/{non_existent_id}",
        headers=headers,
        timeout=10,
    )
    # Planned assertion: fetching a non‑existent item returns 404
    assert item_resp.status_code == 404, "Fetching a non‑existent item should return 404 Not Found"
