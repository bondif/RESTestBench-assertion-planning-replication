import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup_user(email: str, password: str) -> dict:
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": "Test User"},
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    data = resp.json()
    # UserPublic schema must contain at least 'email' and 'id'
    assert isinstance(data, dict)
    assert "email" in data and data["email"] == email
    assert "id" in data
    return data


def _login(email: str, password: str) -> str:
    """Obtain a JWT access token."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data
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
    # Verify ItemPublic fields
    for field in ("id", "title", "owner_id"):
        assert field in item, f"Missing field {field} in item response"
    assert item["title"] == title
    assert item.get("description") == description
    return item


def _update_item(token: str, item_id: str, title: str, description: str) -> dict:
    """Update an existing item."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        json={"title": title, "description": description},
        headers=headers,
    )
    assert resp.status_code == 200, f"Item update failed: {resp.text}"
    return resp.json()


def _get_item(token: str, item_id: str) -> dict:
    """Retrieve an item by its ID."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)
    assert resp.status_code == 200, f"Get item failed: {resp.text}"
    return resp.json()


def test_update_item_as_owner():
    # ----- Arrange -----------------------------------------------------------
    # Create a unique user
    unique_suffix = uuid.uuid4().hex[:8]
    email = f"test_user_{unique_suffix}@example.com"
    password = "StrongPass123!"

    _signup_user(email, password)
    token = _login(email, password)

    # Create an item owned by this user
    original_title = "Original Title"
    original_description = "Original description"
    created_item = _create_item(token, original_title, original_description)

    item_id = created_item["id"]
    owner_id = created_item["owner_id"]

    # ----- Act ---------------------------------------------------------------
    new_title = "Updated Title"
    new_description = "Updated description"
    updated_item = _update_item(token, item_id, new_title, new_description)

    # ----- Assert ------------------------------------------------------------
    # Verify that the response reflects the updates and retains id/owner_id
    assert isinstance(updated_item, dict)
    assert updated_item["id"] == item_id, "Item ID changed after update"
    assert updated_item["owner_id"] == owner_id, "Owner ID changed after update"
    assert updated_item["title"] == new_title, "Title was not updated"
    assert updated_item.get("description") == new_description, "Description was not updated"

    # Fetch the item again to double‑check persistence
    fetched_item = _get_item(token, item_id)
    assert fetched_item["id"] == item_id
    assert fetched_item["owner_id"] == owner_id
    assert fetched_item["title"] == new_title
    assert fetched_item.get("description") == new_description
