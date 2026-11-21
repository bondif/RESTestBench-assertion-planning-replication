import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> None:
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    # The signup endpoint should succeed (200). If it does not, the test cannot continue.
    assert resp.status_code == 200, f"User registration failed: {resp.text}"


def _login(email: str, password: str) -> str:
    """Obtain an access token using the OAuth2 password flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json().get("access_token")
    assert token, "No access token returned"
    return token


def test_get_item_invalid_uuid_rejection():
    """
    Verify that GET /api/v1/items/{id} rejects an invalid UUID format.
    The test uses the string 'not-a-uuid' as the invalid identifier.
    """
    # ----- Arrange ---------------------------------------------------------
    # Create a unique user so the test can run repeatedly without collisions.
    email = f"test-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"
    full_name = "Test User"

    _register_user(email, password, full_name)
    token = _login(email, password)

    headers = {"Authorization": f"Bearer {token}"}

    # ----- Act -------------------------------------------------------------
    resp = requests.get(f"{BASE_URL}/api/v1/items/not-a-uuid", headers=headers)

    # ----- Assert ----------------------------------------------------------
    # The service should reject the malformed UUID with a validation error (422).
    assert resp.status_code == 422, f"Expected 422 for invalid UUID, got {resp.status_code}"
