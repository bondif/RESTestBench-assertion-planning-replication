import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup(email: str, password: str, full_name: str = "Test User"):
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()  # returns UserPublic


def _login(username: str, password: str) -> str:
    """Obtain an access token using the password‑grant flow."""
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
        "scope": "",
    }
    resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=data)
    resp.raise_for_status()
    return resp.json()["access_token"]


def _create_item(token: str, title: str, description: str | None = None):
    """Create an item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()  # returns ItemPublic


def _update_item(token: str, item_id: str, title: str | None = None, description: str | None = None):
    """Attempt to update an existing item."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {}
    if title is not None:
        payload["title"] = title
    if description is not None:
        payload["description"] = description
    resp = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        json=payload,
        headers=headers,
    )
    return resp


def test_user_cannot_update_another_users_item():
    # ----- Arrange -----------------------------------------------------------
    # Create two distinct users
    user_a_email = f"user_a_{uuid.uuid4()}@example.com"
    user_b_email = f"user_b_{uuid.uuid4()}@example.com"
    password = "StrongPass123!"

    _signup(user_a_email, password)
    _signup(user_b_email, password)

    # Log them in to obtain JWTs
    token_a = _login(user_a_email, password)
    token_b = _login(user_b_email, password)

    # User A creates an item
    created_item = _create_item(token_a, title="User A's Item", description="Owned by A")
    item_id = created_item["id"]

    # ----- Act ---------------------------------------------------------------
    # User B attempts to update the item owned by User A
    update_resp = _update_item(token_b, item_id, title="Malicious Update")

    # ----- Assert ------------------------------------------------------------
    # The update must not succeed – the API should reject the operation.
    # We assert that the response is not a successful 200 OK.
    assert update_resp.status_code != 200, (
        f"Expected update to be rejected, but got status {update_resp.status_code}: "
        f"{update_resp.text}"
    )
