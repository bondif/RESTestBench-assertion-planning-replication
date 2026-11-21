import random
import string
import uuid

import pytest
import requests


def _random_string(length: int) -> str:
    return "".join(random.choices(string.ascii_letters + string.digits, k=length))


def _random_email() -> str:
    return f"user_{uuid.uuid4().hex[:12]}@example.com"


def _random_password() -> str:
    # Ensure at least 8 chars and at most 40
    return _random_string(12)


def _random_full_name() -> str:
    return f"User {_random_string(8)}"


def test_register_and_login():
    base_url = "http://localhost:8000"

    email = _random_email()
    password = _random_password()
    full_name = _random_full_name()

    # Register user
    register_url = f"{base_url}/api/v1/users/signup"
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    resp = requests.post(register_url, json=payload)

    # Assertions from planned_assertions
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"

    body = resp.json()
    assert body.get("email") == email, f"Expected email {email}, got {body.get('email')}"
    assert body.get("full_name") == full_name, f"Expected full_name {full_name}, got {body.get('full_name')}"

    # Login with generated credentials
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    login_resp = requests.post(login_url, data=login_data)

    # Successful login response: status 200 and contains access_token
    assert login_resp.status_code == 200, f"Expected login 200, got {login_resp.status_code}: {login_resp.text}"
    login_body = login_resp.json()
    assert "access_token" in login_body, f"Login response missing access_token: {login_body}"
