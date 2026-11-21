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
    # Basic structural check – the endpoint should return JSON.
    assert resp.headers.get("Content-Type", "").startswith("application/json")
    return resp.json()


def _login(email: str, password: str) -> str:
    """Obtain an access token for a user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"grant_type": "password", "username": email, "password": password},
    )
    assert resp.headers.get("Content-Type", "").startswith("application/json")
    token_data = resp.json()
    return token_data["access_token"]


def _create_item(token: str, title: str, description: str = None):
    """Create an item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    assert resp.headers.get("Content-Type", "").startswith("application/json")
    return resp.json()


def _update_item(token: str, item_id: str, title: str = None, description: str = None):
    """Attempt to update an existing item."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {}
    if title is not None:
        payload["title"] = title
    if description is not None:
        payload["description"] = description
    resp = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}", json=payload, headers=headers
    )
    # No explicit assertion about the outcome per the empty `planned_assertions`.
    return resp


def test_cross_user_item_update():
    # ----- First user -------------------------------------------------------
    user1_email = f"user1_{uuid.uuid4().hex}@example.com"
    user1_password = "Password123!"
    _register_user(user1_email, user1_password)

    token1 = _login(user1_email, user1_password)

    item = _create_item(token1, title="First Item", description="Owned by user 1")
    item_id = item["id"]

    # ----- Second user ------------------------------------------------------
    user2_email = f"user2_{uuid.uuid4().hex}@example.com"
    user2_password = "Password123!"
    _register_user(user2_email, user2_password)

    token2 = _login(user2_email, user2_password)

    # ----- Attempt unauthorized update ---------------------------------------
    resp = _update_item(token2, item_id, title="Malicious Update")

    # Minimal structural check – ensure we received a response with JSON body.
    assert resp.headers.get("Content-Type", "").startswith("application/json")
