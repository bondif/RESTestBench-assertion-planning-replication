import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"
    data = resp.json()
    # Verify response structure
    assert isinstance(data, dict)
    assert "email" in data and isinstance(data["email"], str)
    assert "id" in data and isinstance(data["id"], str)
    return data


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data and isinstance(token_data["access_token"], str)
    return token_data["access_token"]


def _create_item(token: str, title: str, description: str | None = None) -> dict:
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    assert resp.status_code == 200, f"Item creation failed: {resp.text}"
    item = resp.json()
    # Verify response structure
    assert isinstance(item, dict)
    for field in ("id", "title", "owner_id"):
        assert field in item, f"Missing field {field} in item response"
    assert isinstance(item["id"], str)
    assert isinstance(item["title"], str)
    assert isinstance(item["owner_id"], str)
    return item


def _delete_item(token: str, item_id: str) -> requests.Response:
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)


def test_user_cannot_delete_other_users_item():
    # ----- First user registration & login -----
    email1 = f"user1_{uuid.uuid4().hex}@example.com"
    pwd1 = "StrongPass123!"
    full_name1 = "User One"
    _register_user(email1, pwd1, full_name1)
    token1 = _login_user(email1, pwd1)

    # ----- First user creates an item -----
    item = _create_item(token1, title="Test Item", description="Owned by first user")
    item_id = item["id"]

    # ----- Second user registration & login -----
    email2 = f"user2_{uuid.uuid4().hex}@example.com"
    pwd2 = "AnotherStrongPass123!"
    full_name2 = "User Two"
    _register_user(email2, pwd2, full_name2)
    token2 = _login_user(email2, pwd2)

    # ----- Second user attempts to delete the first user's item -----
    del_resp = _delete_item(token2, item_id)

    # Expected: 400 with detail "Not enough permissions"
    assert del_resp.status_code == 400, f"Unexpected status {del_resp.status_code}: {del_resp.text}"
    body = del_resp.json()
    assert isinstance(body, dict), "Response body is not a JSON object"
    assert "detail" in body, "Missing 'detail' field in error response"
    assert body["detail"] == "Not enough permissions", (
        f"Unexpected detail message: {body['detail']}"
    )
