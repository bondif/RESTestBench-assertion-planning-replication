import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _create_user(email: str, password: str, full_name: str = "Test User"):
    resp = requests.post(
        f"{BASE_URL}/api/v1/private/users/",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"User creation failed: {resp.text}"
    data = resp.json()
    assert "id" in data, "Created user response missing 'id'"
    return data["id"]


def _login(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json().get("access_token")
    assert isinstance(token, str) and token, "Missing access token"
    return token


def _create_item(token: str, title: str = "Item Title", description: str = "Item Desc"):
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={"title": title, "description": description},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200, f"Item creation failed: {resp.text}"
    item = resp.json()
    for field in ("id", "title", "owner_id"):
        assert field in item, f"Created item missing field '{field}'"
    return item["id"]


def _read_item(token: str, item_id: str):
    return requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers={"Authorization": f"Bearer {token}"},
    )


def test_second_user_cannot_read_another_users_item():
    # ----- Arrange: create two distinct users -----
    pwd = "StrongPass123!"
    email_user1 = f"user1-{uuid.uuid4()}@example.com"
    email_user2 = f"user2-{uuid.uuid4()}@example.com"

    _create_user(email_user1, pwd)
    _create_user(email_user2, pwd)

    token_user1 = _login(email_user1, pwd)
    token_user2 = _login(email_user2, pwd)

    # ----- Act: user1 creates an item -----
    item_id = _create_item(token_user1, title="Secret Item", description="Only owner can see")

    # ----- Assert: user2 cannot read the item -----
    resp = _read_item(token_user2, item_id)

    # The API is expected to forbid access to another user's item.
    # FastAPI typically returns 403 for forbidden resources.
    assert resp.status_code == 403, f"Expected 403, got {resp.status_code}: {resp.text}"

    # Ensure the response does not contain the item payload.
    try:
        payload = resp.json()
    except ValueError:
        payload = {}
    assert not any(key in payload for key in ("id", "title", "owner_id")), "Forbidden response leaked item data"
