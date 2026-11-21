import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def signup_user(email: str, password: str, full_name: str = "Test User"):
    """Create a user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()  # returns UserPublic


def login_user(username: str, password: str) -> str:
    """Obtain an access token for a user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    resp.raise_for_status()
    token_data = resp.json()
    return token_data["access_token"]


def create_user_as(token: str, email: str, password: str):
    """Attempt to create a new user using the authenticated endpoint."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.post(
        f"{BASE_URL}/api/v1/users/",
        json={"email": email, "password": password},
        headers=headers,
    )


def test_normal_user_cannot_create_user():
    # Arrange: create a normal user via public signup and obtain a token
    normal_email = f"normal-{uuid.uuid4()}@example.com"
    normal_password = "StrongPass123!"
    signup_user(normal_email, normal_password)

    token = login_user(normal_email, normal_password)

    # Act: try to create another user while authenticated as the normal user
    new_user_email = f"new-{uuid.uuid4()}@example.com"
    new_user_password = "AnotherPass123!"
    create_resp = create_user_as(token, new_user_email, new_user_password)

    # Assert: the operation should not succeed (i.e., not return HTTP 200)
    assert create_resp.status_code != 200, (
        f"Expected creation to be forbidden for a normal user, "
        f"got status {create_resp.status_code}"
    )
