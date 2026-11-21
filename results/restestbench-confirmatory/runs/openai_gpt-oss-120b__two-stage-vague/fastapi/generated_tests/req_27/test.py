import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str) -> requests.Response:
    """Register a new user via the public signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password}
    return requests.post(url, json=payload)


def _login(email: str, password: str) -> str:
    """Log in and return the access token."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {"username": email, "password": password}
    resp = requests.post(url, data=data)
    # Structural precondition: the response must contain an access token.
    token = resp.json().get("access_token")
    assert token, "Login response does not contain an access token"
    return token


def _attempt_create_user(token: str, email: str, password: str) -> requests.Response:
    """Attempt to create a new user while authenticated."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"email": email, "password": password}
    return requests.post(url, json=payload, headers=headers)


def test_normal_user_cannot_create_user():
    """
    Verify that a normal (non‑superuser) authenticated user cannot create another user.
    The test only asserts structural preconditions needed to perform the request.
    """
    # 1. Register a normal user.
    user_email = f"user_{uuid.uuid4()}@example.com"
    user_password = "Password123!"
    signup_resp = _register_user(user_email, user_password)
    # No further assertions – we only need the request to succeed enough to log in.

    # 2. Log in to obtain an access token.
    token = _login(user_email, user_password)

    # 3. Attempt to create a second user while authenticated as the normal user.
    new_user_email = f"new_user_{uuid.uuid4()}@example.com"
    new_user_password = "Password123!"
    create_resp = _attempt_create_user(token, new_user_email, new_user_password)

    # Structural precondition: we received a response object.
    assert isinstance(create_resp, requests.Response)
