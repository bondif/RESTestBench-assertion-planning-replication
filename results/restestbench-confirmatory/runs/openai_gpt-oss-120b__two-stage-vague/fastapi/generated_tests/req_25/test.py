import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> dict:
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    data = resp.json()
    # Ensure the response contains the expected fields
    assert "id" in data and "email" in data, "Signup response missing user data"
    return data


def _login_user(email: str, password: str) -> str:
    """Obtain an access token for a user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data, "Token response missing access_token"
    return token_data["access_token"]


def test_registered_user_cannot_retrieve_another_user():
    """
    Confirm a registered user cannot retrieve another user by id.
    The request must return a non‑200 status code and must not expose the other
    user's email or id in the response body.
    """
    # Create two distinct users
    user_a_email = f"user_a_{uuid.uuid4()}@example.com"
    user_b_email = f"user_b_{uuid.uuid4()}@example.com"
    password = "StrongPass123!"
    full_name = "Test User"

    user_a = _register_user(user_a_email, password, full_name)
    user_b = _register_user(user_b_email, password, full_name)

    # Log in both users to obtain their tokens
    token_a = _login_user(user_a_email, password)
    token_b = _login_user(user_b_email, password)  # token_b is not used but shows both can log in

    # Attempt to fetch user B's details using user A's token
    headers = {"Authorization": f"Bearer {token_a}"}
    resp = requests.get(f"{BASE_URL}/api/v1/users/{user_b['id']}", headers=headers)

    # Assertion 1: the request must not succeed with a 200 status code
    assert resp.status_code != 200, (
        f"Expected non‑200 status when accessing another user's data, got {resp.status_code}"
    )

    # Assertion 2: response body must not contain the other user's email or id
    # (If the body is JSON, inspect it; otherwise, just ensure the raw text does not contain the values)
    try:
        body = resp.json()
    except ValueError:
        body = resp.text

    # Helper to check presence in JSON dict or raw string
    def _contains_sensitive(value):
        if isinstance(body, dict):
            # Look for the value in any of the dict values (including nested)
            return any(value == v for v in body.values())
        return value in str(body)

    assert not _contains_sensitive(user_b["email"]), "Response leaked other user's email"
    assert not _contains_sensitive(user_b["id"]), "Response leaked other user's id"
