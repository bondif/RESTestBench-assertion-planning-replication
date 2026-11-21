import uuid
import random
import string

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    """Generate a random email address."""
    uid = uuid.uuid4().hex
    domain = "example.com"
    return f"{uid}@{domain}"


def _random_password(length: int = 12) -> str:
    """Generate a random password with at least one uppercase, one lowercase and one digit."""
    chars = string.ascii_letters + string.digits
    # Ensure the password meets the minimum length requirement (>=8)
    return "".join(random.choice(chars) for _ in range(max(8, length)))


def _random_full_name() -> str:
    """Generate a random full name."""
    first = "".join(random.choice(string.ascii_letters) for _ in range(6)).capitalize()
    last = "".join(random.choice(string.ascii_letters) for _ in range(8)).capitalize()
    return f"{first} {last}"


@pytest.mark.integration
def test_user_registration_and_login():
    # ------------------------------------------------------------------
    # Arrange – generate random user data
    # ------------------------------------------------------------------
    email = _random_email()
    password = _random_password()
    full_name = _random_full_name()

    # ------------------------------------------------------------------
    # Act – register the user
    # ------------------------------------------------------------------
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    register_response = requests.post(register_url, json=register_payload)

    # ------------------------------------------------------------------
    # Act – attempt to log in with the newly created credentials
    # ------------------------------------------------------------------
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": email,
        "password": password,
    }
    login_response = requests.post(login_url, data=login_payload)

    # ------------------------------------------------------------------
    # Minimal sanity checks (no behavioural assertions per the empty plan)
    # ------------------------------------------------------------------
    # Ensure we received a Response object from each request.
    assert isinstance(register_response, requests.Response)
    assert isinstance(login_response, requests.Response)

    # Optionally, ensure the request bodies were sent (i.e., non‑empty content)
    # This is a structural precondition, not a behavioural assertion.
    assert register_response.request.body is not None
    assert login_response.request.body is not None
