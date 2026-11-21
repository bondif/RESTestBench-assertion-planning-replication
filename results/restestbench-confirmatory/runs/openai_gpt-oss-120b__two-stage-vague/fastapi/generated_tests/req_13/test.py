import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_login_rejects_wrong_password():
    # ---------- Arrange ----------
    # Create a unique user via the public signup endpoint
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    correct_password = "CorrectPass123!"
    wrong_password = "WrongPass123!"
    signup_payload = {
        "email": email,
        "password": correct_password,
        "full_name": "Test User",
    }

    signup_resp = requests.post(signup_url, json=signup_payload)
    # Pre‑condition: the user must be created successfully
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"

    # ---------- Act ----------
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": email,
        "password": wrong_password,
    }
    login_resp = requests.post(login_url, data=login_payload)

    # ---------- Assert ----------
    # The login attempt with an incorrect password must not succeed (non‑200)
    assert login_resp.status_code != 200, (
        f"Expected non‑200 status for wrong password, got {login_resp.status_code}"
    )

    # The response body must not contain an access_token field
    try:
        body = login_resp.json()
    except ValueError:
        body = {}
    assert "access_token" not in body, "Response should not contain an access_token"
