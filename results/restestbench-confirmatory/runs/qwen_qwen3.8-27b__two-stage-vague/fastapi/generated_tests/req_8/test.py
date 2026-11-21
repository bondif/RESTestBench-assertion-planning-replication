import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"


def get_token(username: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": username,
            "password": password,
        },
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    return resp.json()["access_token"]


def create_user(token: str, email: str, password: str, full_name: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "email": email,
            "password": password,
            "full_name": full_name,
        },
    )
    assert resp.status_code == 200, f"User creation failed: {resp.text}"
    return resp.json()


def create_item(token: str, title: str, description: str = None) -> dict:
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        headers={"Authorization": f"Bearer {token}"},
        json=payload,
    )
    assert resp.status_code == 200, f"Item creation failed: {resp.text}"
    return resp.json()


def test_user_cannot_update_another_users_item():
    # Use a superuser/admin to create two regular users
    admin_token = get_token("admin@example.com", "admin12345")

    # Create user A
    suffix = str(uuid.uuid4())[:8]
    email_a = f"user_a_{suffix}@example.com"
    password_a = "password123"
    user_a = create_user(admin_token, email_a, password_a, "User A")
    user_a_id = user_a["id"]

    # Create user B
    email_b = f"user_b_{suffix}@example.com"
    password_b = "password123"
    user_b = create_user(admin_token, email_b, password_b, "User B")
    user_b_id = user_b["id"]

    # Get tokens for user A and user B
    token_a = get_token(email_a, password_a)
    token_b = get_token(email_b, password_b)

    # User A creates an item
    item = create_item(token_a, "Item owned by A", "This item belongs to user A")
    item_id = item["id"]
    assert item["owner_id"] == user_a_id, "Item owner should be user A"

    # User B attempts to update user A's item
    update_payload = {"title": "Updated by B", "description": "Attempted update by user B"}
    resp = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers={"Authorization": f"Bearer {token_b}"},
        json=update_payload,
    )

    # The update should fail because user B does not own the item
    assert resp.status_code in (400, 403, 404), (
        f"Expected a failure status code (400, 403, or 404) when user B tries to update user A's item, "
        f"but got {resp.status_code}: {resp.text}"
    )
