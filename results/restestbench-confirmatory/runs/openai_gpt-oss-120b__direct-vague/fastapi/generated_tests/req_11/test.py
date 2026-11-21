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
    assert "id" in data and "email" in data, "Invalid signup response"
    return data


def _login(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json().get("access_token")
    assert isinstance(token, str) and token, "Missing access token"
    return token


def _create_item(token: str, title: str, description: str = None):
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    assert resp.status_code == 200, f"Item creation failed: {resp.text}"
    item = resp.json()
    for field in ("id", "title", "owner_id"):
        assert field in item, f"Missing field {field} in item response"
    return item


def _delete_item(token: str, item_id: str):
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)


def _get_item(token: str, item_id: str):
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)


def test_second_user_cannot_delete_item_created_by_another_user():
    # ----- Arrange ---------------------------------------------------------
    # Create two distinct users
    user1_email = f"user1_{uuid.uuid4().hex}@example.com"
    user2_email = f"user2_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"

    user1 = _signup(user1_email, password)
    user2 = _signup(user2_email, password)

    token_user1 = _login(user1_email, password)
    token_user2 = _login(user2_email, password)

    # User 1 creates an item
    item = _create_item(token_user1, title="User1's Item", description="Owned by user1")
    item_id = item["id"]
    assert item["owner_id"] == user1["id"], "Item owner mismatch"

    # ----- Act -------------------------------------------------------------
    # User 2 attempts to delete the item
    delete_resp = _delete_item(token_user2, item_id)

    # ----- Assert ----------------------------------------------------------
    # Expect a forbidden/unauthorized response (FastAPI typically returns 403)
    assert delete_resp.status_code == 403, (
        f"Expected 403 Forbidden when deleting another user's item, got "
        f"{delete_resp.status_code}: {delete_resp.text}"
    )
    # Response should contain a message field explaining the error
    delete_json = delete_resp.json()
    assert isinstance(delete_json, dict), "Delete error response is not JSON"
    assert "detail" in delete_json or "message" in delete_json, (
        "Delete error response missing 'detail' or 'message' field"
    )

    # Verify the item still exists after the failed delete
    get_resp = _get_item(token_user1, item_id)
    assert get_resp.status_code == 200, f"Item disappeared after unauthorized delete: {get_resp.text}"
    fetched_item = get_resp.json()
    assert fetched_item["id"] == item_id, "Fetched item ID mismatch"
    assert fetched_item["owner_id"] == user1["id"], "Fetched item owner mismatch"

    # ----- Cleanup ---------------------------------------------------------
    # Delete the item with the rightful owner to keep test idempotent
    cleanup_resp = _delete_item(token_user1, item_id)
    assert cleanup_resp.status_code == 200, f"Cleanup delete failed: {cleanup_resp.text}"
