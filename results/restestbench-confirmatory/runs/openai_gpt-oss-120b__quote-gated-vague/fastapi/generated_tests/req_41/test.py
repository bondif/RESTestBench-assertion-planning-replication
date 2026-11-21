import uuid
import random
import string

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    """Generate a random email address for test user creation."""
    rand_str = "".join(random.choices(string.ascii_lowercase + string.digits, k=8))
    return f"{rand_str}@example.com"


def _login_as_superuser() -> str:
    """Log in with the known superuser credentials and return the access token."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    resp = requests.post(login_url, data=payload)
    # Assertion: superuser exists and login succeeds
    assert resp.status_code == 200, f"Login failed with status {resp.status_code}"
    token_data = resp.json()
    assert "access_token" in token_data, "access_token missing in login response"
    return token_data["access_token"]


def _register_user() -> dict:
    """Register a new user via the public signup endpoint and return the user payload."""
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    email = _random_email()
    payload = {
        "email": email,
        "password": "TestPass123!",
        "full_name": "Test User",
    }
    resp = requests.post(signup_url, json=payload)
    assert resp.status_code == 200, f"Signup failed with status {resp.status_code}"
    return resp.json()  # Expected to conform to UserPublic schema


def _delete_user(user_id: str, token: str) -> requests.Response:
    """Delete a user by ID using the superuser token."""
    delete_url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(delete_url, headers=headers)


def test_superuser_can_delete_registered_user():
    """
    Verify that a superuser (admin@example.com) can delete a user that was registered
    via the public signup endpoint.
    """
    # Arrange: obtain superuser token
    token = _login_as_superuser()

    # Arrange: create a regular user to be deleted
    user = _register_user()
    assert "id" in user, "Created user response missing 'id'"
    user_id = user["id"]

    # Act: attempt deletion with superuser credentials
    delete_resp = _delete_user(user_id, token)

    # Assert: superuser can delete the registered user
    assert delete_resp.status_code == 200, f"Delete failed with status {delete_resp.status_code}"
