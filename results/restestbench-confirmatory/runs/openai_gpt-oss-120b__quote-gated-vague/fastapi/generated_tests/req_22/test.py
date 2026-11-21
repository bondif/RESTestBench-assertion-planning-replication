import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _login_superuser() -> str:
    """Obtain an access token for the superuser."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": "admin@example.com", "password": "password123"},
    )
    # The login endpoint must succeed for the test to be meaningful.
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json().get("access_token")
    assert token, "No access token returned"
    return token


def test_superuser_can_create_user():
    """Verify a superuser can create a new user and validate the response values."""
    token = _login_superuser()
    headers = {"Authorization": f"Bearer {token}"}

    # Create a unique email to avoid collisions with existing users.
    new_email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    payload = {
        "email": new_email,
        "password": "StrongPass123!",
        # optional fields can be omitted to test defaults
    }

    resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=payload,
        headers=headers,
    )
    # The operation should succeed for a superuser.
    assert resp.status_code == 200, f"User creation failed: {resp.text}"
    data = resp.json()

    # Validate key response values.
    assert data["email"] == new_email, "Returned email does not match the one sent"
    assert "id" in data and isinstance(data["id"], str) and data["id"], "Response missing a valid user id"
    # Defaults defined in the schema: active = True, superuser = False
    assert data.get("is_active", True) is True, "is_active should be True by default"
    assert data.get("is_superuser", False) is False, "is_superuser should be False by default"
