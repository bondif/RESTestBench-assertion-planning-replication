import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup_user(email: str, password: str, full_name: str) -> dict:
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()  # returns UserPublic


def _login_user(username: str, password: str) -> str:
    """Obtain an access token for a user."""
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
        "scope": "",
    }
    resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=data)
    resp.raise_for_status()
    token = resp.json()["access_token"]
    return token


def _create_item(token: str, title: str, description: str | None = None) -> dict:
    """Create an item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()  # returns ItemPublic


def _read_item(token: str, item_id: str) -> requests.Response:
    """Attempt to read an item with the given token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)


@pytest.mark.integration
def test_second_user_cannot_read_another_users_item():
    """
    Verify that a second user is prohibited from reading another user's item.
    The system should deny access when a second user attempts to read another user's item.
    """
    # ----- Arrange ---------------------------------------------------------
    # Create two distinct users
    user1_email = f"user1_{uuid.uuid4()}@example.com"
    user2_email = f"user2_{uuid.uuid4()}@example.com"
    password = "StrongPass123!"

    user1 = _signup_user(user1_email, password, "User One")
    user2 = _signup_user(user2_email, password, "User Two")

    # Obtain tokens for both users
    token_user1 = _login_user(user1_email, password)
    token_user2 = _login_user(user2_email, password)

    # User 1 creates an item
    item = _create_item(token_user1, title="Secret Item", description="Owned by user1")
    item_id = item["id"]

    # ----- Act -------------------------------------------------------------
    # User 2 attempts to read the item created by User 1
    response = _read_item(token_user2, item_id)

    # ----- Assert ----------------------------------------------------------
    # Access must be denied – the API should respond with a client‑error status.
    # A 403 Forbidden is the typical response for an authorization failure.
    assert response.status_code == 403, (
        f"Expected status code 403 (Forbidden) when a second user reads another user's "
        f"item, got {response.status_code}. Response body: {response.text}"
    )
