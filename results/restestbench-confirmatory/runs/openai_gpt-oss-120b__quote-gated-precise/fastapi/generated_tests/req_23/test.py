import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> dict:
    """Register a normal user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    # Structural precondition: the endpoint must return JSON with an ``id`` field.
    data = resp.json()
    assert "id" in data
    return data


def _login_as_superuser(username: str, password: str) -> str:
    """Obtain an access token for the super‑user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    token_data = resp.json()
    # Structural precondition: the token response must contain ``access_token``.
    assert "access_token" in token_data
    return token_data["access_token"]


def _get_user_by_id(user_id: str, token: str) -> requests.Response:
    """Retrieve a user by ID using the supplied bearer token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)


def test_register_user_and_retrieve_with_superuser_token():
    # 1. Register a new normal user.
    unique_email = f"user_{uuid.uuid4()}@example.com"
    password = "StrongPass123!"
    full_name = "Test User"
    created_user = _register_user(unique_email, password, full_name)

    # 2. Authenticate as the superuser to obtain an access token.
    superuser_token = _login_as_superuser("admin@example.com", "password123")

    # 3. Retrieve the newly created user by its ID using the superuser token.
    response = _get_user_by_id(created_user["id"], superuser_token)

    # Minimal structural check: the request succeeded and returned JSON.
    assert response.ok
    assert isinstance(response.json(), dict)
