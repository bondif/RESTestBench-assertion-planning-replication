import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str = "Test User"):
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()  # returns UserPublic schema


def _login_user(email: str, password: str) -> str:
    """Obtain an access token for a user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    resp.raise_for_status()
    token_data = resp.json()  # Token schema
    return token_data["access_token"]


def _get_user_by_id(user_id: str, token: str) -> requests.Response:
    """Attempt to retrieve a user by ID using the provided token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)


def _unique_email() -> str:
    """Generate a unique email address for testing."""
    return f"{uuid.uuid4()}@example.com"


@pytest.mark.integration
def test_registered_user_cannot_retrieve_other_user():
    # Arrange: create two distinct users
    password = "Password123!"
    user1_info = _register_user(_unique_email(), password)
    user2_info = _register_user(_unique_email(), password)

    # Act: log in as the first user and try to fetch the second user's data
    token_user1 = _login_user(user1_info["email"], password)
    response = _get_user_by_id(user2_info["id"], token_user1)

    # Assert: the request must not succeed (i.e., not return HTTP 200)
    assert response.status_code != 200, (
        f"Expected non‑200 status when user {user1_info['id']} "
        f"retrieves another user {user2_info['id']}, got {response.status_code}"
    )
