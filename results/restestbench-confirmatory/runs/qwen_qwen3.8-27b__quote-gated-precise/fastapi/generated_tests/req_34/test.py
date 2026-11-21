import random
import string
import uuid

import pytest
import requests


def _random_email() -> str:
    random_part = "".join(random.choices(string.ascii_lowercase + string.digits, k=10))
    return f"user_{random_part}_{uuid.uuid4().hex[:8]}@example.com"


def _random_password() -> str:
    # Ensure length >= 8 and <= 40
    return "".join(random.choices(string.ascii_letters + string.digits, k=16))


def _random_full_name() -> str:
    first = "".join(random.choices(string.ascii_uppercase + string.ascii_lowercase, k=5))
    last = "".join(random.choices(string.ascii_uppercase + string.ascii_lowercase, k=6))
    return f"{first} {last}"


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

    # Verify the user can successfully login
    assert login_resp.status_code == 200, f"Expected login 200, got {login_resp.status_code}: {login_resp.text}"
    login_body = login_resp.json()
    assert "access_token" in login_body, f"Expected access_token in login response, got {login_body}"
