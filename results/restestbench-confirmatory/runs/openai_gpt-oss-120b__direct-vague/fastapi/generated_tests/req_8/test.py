import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup(email: str, password: str, full_name: str = "Test User"):
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    data = resp.json()
    assert "id" in data and "email" in data
    return data


def _login(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json().get("access_token")
    assert isinstance(token, str) and token
    return token


def _create_item(token: str, title: str, description: str = None):
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    assert resp.status_code == 200, f"Create item failed: {resp.text}"
    item = resp.json()
    for field in ("id", "title", "owner_id"):
        assert field in item, f"Missing {field} in item response"
    return item


def _update_item(token: str, item_id: str, new_title: str):
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": new_title}
    return requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}", json=payload, headers=headers
    )


def _get_item(token: str, item_id: str):
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)
    assert resp.status_code == 200, f"Get item failed: {resp.text}"
    return resp.json()


def test_user_cannot_update_another_users_item():
    # ----- Arrange ---------------------------------------------------------
    # Create two distinct users
    email_user1 = f"user1_{uuid.uuid4().hex}@example.com"
    email_user2 = f"user2_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"

    user1 = _signup(email_user1, password)
    user2 = _signup(email_user2, password)

    token_user1 = _login(email_user1, password)
    token_user2 = _login(email_user2, password)

    # User1 creates an item
    original_title = "Original Title"
    item = _create_item(token_user1, title=original_title)
    item_id = item["id"]
    assert item["owner_id"] == user1["id"]

    # ----- Act -------------------------------------------------------------
    # User2 attempts to update User1's item
    resp = _update_item(token_user2, item_id, new_title="Hacked Title")

    # ----- Assert ----------------------------------------------------------
    # Expect forbidden (or unauthorized) response
    assert resp.status_code in (401, 403), (
        f"Expected 401 or 403 when updating another user's item, got {resp.status_code}"
    )
    # The response should contain a JSON error structure
    try:
        err_body = resp.json()
        assert isinstance(err_body, dict)
        # FastAPI validation errors contain a "detail" key
        assert "detail" in err_body
    except ValueError:
        pytest.fail("Error response is not JSON")

    # Verify the item was not modified
    fetched_item = _get_item(token_user1, item_id)
    assert fetched_item["title"] == original_title, "Item title was unexpectedly changed"
