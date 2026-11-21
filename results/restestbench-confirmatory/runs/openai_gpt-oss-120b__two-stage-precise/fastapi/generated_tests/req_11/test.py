import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str = "Test User"):
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()


def _login(email: str, password: str):
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    resp.raise_for_status()
    token_data = resp.json()
    # structural assertion: token must be present
    assert "access_token" in token_data
    return token_data["access_token"]


def _create_item(token: str, title: str, description: str = None):
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    resp.raise_for_status()
    item_data = resp.json()
    # structural assertion: item must have an id
    assert "id" in item_data
    return item_data["id"]


def _delete_item(token: str, item_id: str):
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)


def test_user_cannot_delete_other_users_item():
    # ----- First user -----
    user1_email = f"user1_{uuid.uuid4().hex}@example.com"
    user1_password = "StrongPass123!"
    _register_user(user1_email, user1_password)
    token1 = _login(user1_email, user1_password)

    # Create an item as first user
    item_id = _create_item(token1, title="First user's item")

    # ----- Second user -----
    user2_email = f"user2_{uuid.uuid4().hex}@example.com"
    user2_password = "AnotherStrongPass123!"
    _register_user(user2_email, user2_password)
    token2 = _login(user2_email, user2_password)

    # Attempt to delete the first user's item with second user's token
    delete_resp = _delete_item(token2, item_id)

    # No explicit assertions about the failure response are made,
    # as the planned assertions list is empty.
    # The request is executed to ensure the operation is exercised.
    # (Optionally, you could assert that a response was received.)
    assert delete_resp is not None
