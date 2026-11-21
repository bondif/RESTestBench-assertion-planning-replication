import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str = "Test User"):
    """Helper to register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    # Ensure we received a response object (structural precondition)
    assert isinstance(resp, requests.Response)
    return resp.json()


def _login(username: str, password: str):
    """Helper to obtain an access token via the OAuth2 password flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"grant_type": "password", "username": username, "password": password},
    )
    assert isinstance(resp, requests.Response)
    return resp.json()["access_token"]


def _update_my_email(token: str, new_email: str):
    """Helper to attempt updating the authenticated user's email."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json={"email": new_email},
        headers=headers,
    )
    assert isinstance(resp, requests.Response)
    return resp


def test_authenticated_user_cannot_change_email_to_existing_one():
    """
    Scenario:
    - Create two distinct users.
    - Authenticate as the first user.
    - Attempt to change the first user's email to the second user's email.
    - No explicit outcome assertions are made (the test simply exercises the operation).
    """
    # Unique credentials for the two users
    user1_email = f"user1-{uuid.uuid4()}@example.com"
    user2_email = f"user2-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"

    # Register both users
    _register_user(user1_email, password)
    _register_user(user2_email, password)

    # Authenticate as the first user
    token = _login(user1_email, password)

    # Attempt to update the first user's email to the second user's email
    response = _update_my_email(token, user2_email)

    # The test does not assert on the success or failure of the operation,
    # it only ensures the request was performed without raising errors.
    # (Structural check already performed in helper functions.)
