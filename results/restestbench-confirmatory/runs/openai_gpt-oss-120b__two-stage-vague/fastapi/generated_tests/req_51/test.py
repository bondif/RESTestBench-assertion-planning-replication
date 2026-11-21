import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str) -> None:
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password},
    )
    # The signup endpoint should succeed (200). No further assertions needed for the test.
    assert resp.status_code == 200


def _login(email: str, password: str) -> str:
    """Obtain an access token for the given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200
    return resp.json()["access_token"]


def test_update_password_me_rejects_oversized_new_password():
    """
    Verify that an authenticated user cannot update their password with a
    new_password longer than 128 characters (expect HTTP 422).
    """
    # Arrange: create a user and obtain a token
    email = f"test-{uuid.uuid4()}@example.com"
    password = "ValidPass123!"  # meets the 8‑40 character requirement
    _register_user(email, password)
    token = _login(email, password)

    # Act: attempt to update password with an overly long new_password
    long_password = "a" * 129  # exactly 129 characters
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"current_password": password, "new_password": long_password}
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password", json=payload, headers=headers
    )

    # Assert: the API should reject the request with a validation error (422)
    assert resp.status_code == 422


def test_reset_password_rejects_oversized_new_password():
    """
    Verify that a password reset request with a new_password longer than 128
    characters is rejected (expect HTTP 422).
    """
    # Arrange: construct an overly long new_password
    long_password = "b" * 129  # exactly 129 characters
    payload = {"token": "dummy-token", "new_password": long_password}

    # Act: send the reset password request
    resp = requests.post(f"{BASE_URL}/api/v1/reset-password/", json=payload)

    # Assert: the API should reject the request with a validation error (422)
    assert resp.status_code == 422
