import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup(email: str, password: str, full_name: str) -> dict:
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()  # returns UserPublic


def _login(username: str, password: str) -> str:
    """Obtain an access token using the OAuth2 password flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    resp.raise_for_status()
    return resp.json()["access_token"]  # Token schema


def _create_item(token: str, title: str, description: str | None = None) -> dict:
    """Create an item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()  # ItemPublic


def _delete_item(token: str, item_id: str) -> requests.Response:
    """Attempt to delete an item."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)


def test_second_user_cannot_delete_item_created_by_another_user():
    # ----- Arrange -----------------------------------------------------------
    # Create two distinct users
    user1_email = f"user1-{uuid.uuid4()}@example.com"
    user2_email = f"user2-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"

    _signup(user1_email, password, "User One")
    _signup(user2_email, password, "User Two")

    # Log them in to obtain access tokens
    token_user1 = _login(user1_email, password)
    token_user2 = _login(user2_email, password)

    # User 1 creates an item
    item = _create_item(token_user1, title="Test Item", description="Owned by user 1")
    item_id = item["id"]

    # ----- Act ---------------------------------------------------------------
    # User 2 attempts to delete the item created by User 1
    delete_resp = _delete_item(token_user2, item_id)

    # ----- Assert ------------------------------------------------------------
    # The second user must not be allowed to delete the other user's item.
    # According to the requirement, a successful deletion would return 200.
    # Therefore we assert that the response status code is NOT 200.
    assert delete_resp.status_code != 200
