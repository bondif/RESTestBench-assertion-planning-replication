import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"Failed to register user: {resp.text}"
    return resp.json()


def _login(username: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    assert resp.status_code == 200, f"Failed to login: {resp.text}"
    return resp.json()["access_token"]


def test_second_user_cannot_read_another_users_item():
    # Create two distinct users
    email1 = f"user1_{uuid.uuid4().hex[:8]}@example.com"
    email2 = f"user2_{uuid.uuid4().hex[:8]}@example.com"
    password = "Str0ngPass123!"

    user1 = _register_user(email1, password, "User One")
    user2 = _register_user(email2, password, "User Two")

    # Login as user1 and create an item
    token1 = _login(email1, password)
    headers1 = {"Authorization": f"Bearer {token1}"}

    item_resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={"title": "Secret Item", "description": "Owned by user1"},
        headers=headers1,
    )
    assert item_resp.status_code == 200, f"Failed to create item: {item_resp.text}"
    item = item_resp.json()
    item_id = item["id"]

    # Login as user2 and attempt to read user1's item
    token2 = _login(email2, password)
    headers2 = {"Authorization": f"Bearer {token2}"}

    read_resp = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers2,
    )

    # Access should be denied (403 Forbidden or 404 Not Found)
    assert read_resp.status_code in (403, 404), (
        f"Expected access denied (403 or 404), but got {read_resp.status_code}: {read_resp.text}"
    )
