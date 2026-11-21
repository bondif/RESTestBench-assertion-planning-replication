import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup_user(email: str, password: str, full_name: str = "Test User"):
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200
    data = resp.json()
    # The response should contain at least the user's email and id.
    assert "email" in data
    assert "id" in data
    return data


def _login_user(email: str, password: str) -> str:
    """Obtain an access token for a user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200
    token_data = resp.json()
    # The token response must contain an access token.
    assert "access_token" in token_data
    return token_data["access_token"]


def _create_item(token: str, title: str, description: str | None = None):
    """Create an item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    assert resp.status_code == 200
    item = resp.json()
    # The created item must contain an id and owner_id.
    assert "id" in item
    assert "owner_id" in item
    return item


def _delete_own_user(token: str):
    """Delete the currently authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.delete(f"{BASE_URL}/api/v1/users/me", headers=headers)
    assert resp.status_code == 200
    msg = resp.json()
    # The delete endpoint returns a message object.
    assert "message" in msg
    return msg


def test_user_deletes_own_account_and_its_items():
    """
    Verify that a user can delete their own account.
    The test exercises the full flow:
    1. Register a new user.
    2. Log in to obtain an access token.
    3. Create an item belonging to that user.
    4. Delete the user via the “delete own user” endpoint.
    No assertions are made about the side‑effect on items, as the
    `planned_assertions` list is empty.
    """
    # 1. Register a unique user.
    unique_email = f"user-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"
    _signup_user(email=unique_email, password=password)

    # 2. Log in and retrieve an access token.
    token = _login_user(email=unique_email, password=password)

    # 3. Create an item for the user.
    item = _create_item(token=token, title="Test Item", description="A test description")

    # 4. Delete the user themselves.
    _delete_own_user(token=token)

    # The test ends here; no further assertions about the item's existence are made.
