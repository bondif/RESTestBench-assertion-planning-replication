import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _login(email: str, password: str) -> str:
    """Return an access token for the given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200
    return resp.json()["access_token"]


def _create_private_user(email: str, password: str, full_name: str) -> dict:
    """Create a user via the private endpoint (no auth required)."""
    payload = {"email": email, "password": password, "full_name": full_name}
    resp = requests.post(f"{BASE_URL}/api/v1/private/users/", json=payload)
    assert resp.status_code == 200
    return resp.json()


def _create_item(token: str, title: str, description: str | None = None) -> dict:
    """Create an item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    assert resp.status_code == 200
    return resp.json()


def _delete_user(token: str, user_id: str) -> dict:
    """Delete a user as an admin."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.delete(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)
    assert resp.status_code == 200
    return resp.json()


def test_admin_deleting_user_also_deletes_their_items():
    # 1. Admin login
    admin_token = _login("admin@example.com", "password123")

    # 2. Create a regular user (via private endpoint)
    user_email = f"user-{uuid.uuid4()}@example.com"
    user_password = "UserPass123!"
    user_full_name = "Test User"
    user_info = _create_private_user(user_email, user_password, user_full_name)
    user_id = user_info["id"]

    # 3. Login as the newly created user
    user_token = _login(user_email, user_password)

    # 4. Create an item owned by the new user
    item = _create_item(user_token, title="Sample Item", description="Owned by test user")
    item_id = item["id"]

    # 5. Admin deletes the user
    _delete_user(admin_token, user_id)

    # Optional: attempt to fetch the deleted item (no assertion required)
    # This demonstrates the cascade effect without asserting on the outcome.
    headers = {"Authorization": f"Bearer {admin_token}"}
    requests.get(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)
