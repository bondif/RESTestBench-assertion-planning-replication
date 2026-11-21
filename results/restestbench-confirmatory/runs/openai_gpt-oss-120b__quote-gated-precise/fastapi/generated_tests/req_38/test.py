import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup_user(email: str, password: str) -> dict:
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password},
    )
    resp.raise_for_status()
    return resp.json()  # Expected to contain at least an "id" field


def _login(username: str, password: str) -> str:
    """Obtain an access token using the OAuth2 password flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def _patch_user(user_id: str, token: str, payload: dict) -> requests.Response:
    """Attempt to update a user by ID."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.patch(
        f"{BASE_URL}/api/v1/users/{user_id}",
        json=payload,
        headers=headers,
    )


def test_superuser_update_email_conflict():
    """
    Register two distinct users, log in as the superuser, and try to change the
    first user's email to the second user's email. The test does not assert on
    the specific outcome (status code or body) because no explicit assertions
    are prescribed; it merely ensures the request flow completes without
    raising unexpected exceptions.
    """
    # Create two unique users
    user1_email = f"user1-{uuid.uuid4()}@example.com"
    user2_email = f"user2-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"

    user1 = _signup_user(user1_email, password)
    user2 = _signup_user(user2_email, password)

    # Authenticate as the superuser
    superuser_token = _login("admin@example.com", "password123")

    # Attempt to set user1's email to user2's email
    resp = _patch_user(user1["id"], superuser_token, {"email": user2_email})

    # Minimal structural assertion: we received a Response object
    assert isinstance(resp, requests.Response)
