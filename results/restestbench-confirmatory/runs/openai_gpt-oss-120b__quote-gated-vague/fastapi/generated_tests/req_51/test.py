import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    """Generate a unique email address for testing."""
    return f"test_user_{uuid.uuid4().hex}@example.com"


def _register_user(email: str, password: str) -> None:
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": "Test User"},
    )
    # The signup endpoint should succeed (200). If it does not, the test cannot continue.
    assert resp.status_code == 200, f"User registration failed: {resp.text}"


def _login(email: str, password: str) -> str:
    """Obtain an access token using the OAuth2 password flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": email,
            "password": password,
        },
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json().get("access_token")
    assert token, "No access token returned"
    return token


def _update_password(token: str, current_password: str, new_password: str) -> requests.Response:
    """Attempt to update the authenticated user's password."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"current_password": current_password, "new_password": new_password}
    return requests.patch(
        f"{BASE_URL}/api/v1/users/me/password", json=payload, headers=headers
    )


def test_password_update_rejects_over_128_chars():
    """
    Password update should reject new_password longer than 128 characters.
    The test uses a password of exactly 129 characters.
    """
    # Arrange: create and authenticate a user
    email = _random_email()
    original_password = "ValidPass123!"
    _register_user(email, original_password)
    token = _login(email, original_password)

    # Act: try to set a new password that is 129 characters long
    too_long_password = "a" * 129
    resp = _update_password(token, original_password, too_long_password)

    # Assert: the API must reject the request (validation error)
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"
