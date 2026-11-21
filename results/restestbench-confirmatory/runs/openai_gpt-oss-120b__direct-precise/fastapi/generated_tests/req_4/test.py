import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> dict:
    """Register a new user via the public signup endpoint."""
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
    """Obtain an access token for a user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data and isinstance(token_data["access_token"], str)
    return token_data["access_token"]


def _create_item(token: str, title: str, description: str) -> dict:
    """Create an item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={"title": title, "description": description},
        headers=headers,
    )
    assert resp.status_code == 200, f"Item creation failed: {resp.text}"
    item = resp.json()
    # Verify item structure
    assert isinstance(item, dict)
    assert "id" in item and isinstance(item["id"], str)
    assert "owner_id" in item and isinstance(item["owner_id"], str)
    assert item["title"] == title
    return item


def _read_item(token: str, item_id: str) -> requests.Response:
    """Attempt to read an item with the provided token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)


def test_item_permission_denied():
    # ---------- Step 1: Register & login first user ----------
    email1 = f"user1-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"
    full_name1 = "Test User One"
    _register_user(email1, password, full_name1)
    token1 = _login_user(email1, password)

    # ---------- Step 2: Create an item with first user ----------
    item = _create_item(token1, title="Test Item", description="Created for permission test")
    item_id = item["id"]

    # ---------- Step 3: Register & login second user ----------
    email2 = f"user2-{uuid.uuid4()}@example.com"
    full_name2 = "Test User Two"
    _register_user(email2, password, full_name2)
    token2 = _login_user(email2, password)

    # ---------- Step 4: Attempt to read the item with second user's token ----------
    resp = _read_item(token2, item_id)

    # Expected: 400 Bad Request with specific detail message
    assert resp.status_code == 400, f"Expected 400, got {resp.status_code}: {resp.text}"
    json_body = resp.json()
    assert isinstance(json_body, dict), "Response body is not a JSON object"
    assert "detail" in json_body, "Missing 'detail' field in error response"
    assert json_body["detail"] == "Not enough permissions", (
        f"Unexpected detail message: {json_body['detail']}"
    )
