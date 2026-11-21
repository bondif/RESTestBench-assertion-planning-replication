import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    return f"user-{uuid.uuid4()}@example.com"


@pytest.fixture(scope="function")
def user_credentials():
    """Create a new user and return its credentials."""
    email = _random_email()
    password = "ValidPass123"  # meets minLength 8
    payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload)
    resp.raise_for_status()  # ensure user creation succeeded
    return {"email": email, "password": password}


@pytest.fixture(scope="function")
def auth_token(user_credentials):
    """Obtain an OAuth2 access token for the given user."""
    data = {
        "username": user_credentials["email"],
        "password": user_credentials["password"],
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,  # form‑encoded as required by the spec
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def test_password_update_rejects_short_current_password(auth_token):
    """
    Password update must reject a current_password that is 7 characters long.
    When rejected, the response should be a 422 validation error.
    """
    headers = {"Authorization": f"Bearer {auth_token}"}
    payload = {
        "current_password": "shortpw",      # 7 characters, below minLength 8
        "new_password": "NewValidPass1",   # valid new password (>=8 chars)
    }
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json=payload,
        headers=headers,
    )
    assert resp.status_code == 422
