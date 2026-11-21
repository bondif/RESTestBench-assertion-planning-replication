import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str = "Test User"):
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"
    data = resp.json()
    assert "email" in data and "id" in data
    return data


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data
    return token_data["access_token"]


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


def _update_item(token: str, item_id: str, title: str = None, description: str = None):
    headers = {"Authorization": f"Bearer {token}"}
    payload = {}
    if title is not None:
        payload["title"] = title
    if description is not None:
        payload["description"] = description
    resp = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}", json=payload, headers=headers
    )
    return resp


def test_user_cannot_update_other_users_item():
    # ---------- First user ----------
    email1 = f"testuser1-{uuid.uuid4()}@example.com"
    password1 = "StrongPass123!"
    _register_user(email1, password1)
    token1 = _login_user(email1, password1)

    # Create an item owned by first user
    item = _create_item(token1, title="First user item", description="Owned by user 1")
    item_id = item["id"]

    # ---------- Second user ----------
    email2 = f"testuser2-{uuid.uuid4()}@example.com"
    password2 = "AnotherStrongPass123!"
    _register_user(email2, password2)
    token2 = _login_user(email2, password2)

    # Attempt to update the first user's item with second user's token
    resp = _update_item(token2, item_id, title="Malicious update")

    # Expected failure: 400 with specific detail message
    assert resp.status_code == 400, f"Expected 400, got {resp.status_code}: {resp.text}"
    body = resp.json()
    assert "detail" in body, f"'detail' not in response body: {body}"
    assert body["detail"] == "Not enough permissions", (
        f"Unexpected detail message: {body['detail']}"
    )
