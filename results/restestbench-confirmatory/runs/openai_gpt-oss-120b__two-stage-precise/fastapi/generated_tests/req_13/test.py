import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"
SIGNUP_URL = f"{BASE_URL}/api/v1/users/signup"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"


def test_login_with_incorrect_password():
    # --- Register a new user -------------------------------------------------
    email = f"test-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }

    signup_resp = requests.post(SIGNUP_URL, json=signup_payload)
    # Structural precondition: registration should succeed (200 OK)
    assert signup_resp.status_code == 200

    # --- Attempt to log in with the correct email but wrong password ----------
    login_payload = {
        "grant_type": "password",
        "username": email,
        "password": "WrongPassword!",
    }

    login_resp = requests.post(LOGIN_URL, data=login_payload)
    # Planned assertions
    assert login_resp.status_code == 400
    json_body = login_resp.json()
    assert "detail" in json_body
    assert json_body["detail"] == "Incorrect email or password"
