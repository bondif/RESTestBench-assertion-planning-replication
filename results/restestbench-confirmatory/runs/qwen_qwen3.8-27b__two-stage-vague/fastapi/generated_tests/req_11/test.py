import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"


def _unique_email():
    return f"user_{uuid.uuid4().hex[:8]}@example.com"


def _register_user(email, password="password123", full_name="Test User"):
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"Failed to register user: {resp.text}"
    return resp.json()


def _login(email, password):
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Failed to login: {resp.text}"
    return resp.json()["access_token"]


def test_second_user_cannot_delete_another_users_item():
    # Create two distinct users
    email1 = _unique_email()
    email2 = _unique_email()
    password = "password123"

    user1 = _register_user(email1, password, "User One")
    user2 = _register_user(email2, password, "User Two")

    token1 = _login(email1, password)
    token2 = _login(email2, password)

    headers1 = {"Authorization": f"Bearer {token1}"}
    headers2 = {"Authorization": f"Bearer {token2}"}

    # User 1 creates an item
    item_payload = {"title": "Item owned by user1", "description": "Test item"}
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=item_payload, headers=headers1)
    assert resp.status_code == 200, f"Failed to create item: {resp.text}"
    item = resp.json()
    item_id = item["id"]
    assert item["owner_id"] == user1["id"], "Item owner should be user1"

    # User 2 attempts to delete the item created by user 1
    resp_delete = requests.delete(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers2)

    # The second user cannot delete an item created by another user.
    # Expect a non-success status (e.g., 403 Forbidden or 404 Not Found)
    assert resp_delete.status_code != 200, "Second user should not be able to delete another user's item"
    assert resp_delete.status_code in (403, 404), f"Expected 403 or 404, got {resp_delete.status_code}"
