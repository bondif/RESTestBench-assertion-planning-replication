import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> dict:
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
        timeout=5,
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    data = resp.json()
    # The response should match the UserPublic schema (at least contain id and email)
    assert isinstance(data, dict)
    assert "id" in data and isinstance(data["id"], str)
    assert "email" in data and data["email"] == email
    return data


def _login_user(email: str, password: str) -> str:
    """Obtain an access token for a user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
        timeout=5,
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data and isinstance(token_data["access_token"], str)
    return token_data["access_token"]


def _get_user(user_id: str, token: str) -> requests.Response:
    """Attempt to retrieve a user by id using the supplied bearer token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers, timeout=5)


def test_registered_user_cannot_retrieve_another_user_by_id():
    # Create two distinct users
    user_a_email = f"user_a_{uuid.uuid4().hex}@example.com"
    user_b_email = f"user_b_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"
    full_name_a = "User A"
    full_name_b = "User B"

    user_a = _register_user(user_a_email, password, full_name_a)
    user_b = _register_user(user_b_email, password, full_name_b)

    # Log in both users and obtain tokens
    token_a = _login_user(user_a_email, password)
    token_b = _login_user(user_b_email, password)

    # User A tries to fetch User B's details
    resp = _get_user(user_b["id"], token_a)

    # The API must NOT allow this; expect a 403 Forbidden (or 404 Not Found) response.
    # We assert the exact status code that the implementation should return.
    assert resp.status_code == 403, (
        f"Expected 403 Forbidden when accessing another user's data, got "
        f"{resp.status_code}. Response body: {resp.text}"
    )

    # Verify the error payload follows FastAPI's validation error format
    error_body = resp.json()
    assert isinstance(error_body, dict), "Error response is not a JSON object"
    # FastAPI typically returns a 'detail' field with a string message
    assert "detail" in error_body, "Error response missing 'detail' field"
    assert isinstance(error_body["detail"], str), "'detail' field should be a string"
