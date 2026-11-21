import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"
    data = resp.json()
    # Expected fields: email, id, is_active, is_superuser, full_name
    for field in ("email", "id"):
        assert field in data, f"Missing '{field}' in registration response"
    return data


def _login(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data, "access_token missing in login response"
    return token_data["access_token"]


def _create_item(token: str, title: str, description: str | None) -> dict:
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    assert resp.status_code == 200, f"Item creation failed: {resp.text}"
    item = resp.json()
    # Verify required fields
    for field in ("id", "title", "owner_id"):
        assert field in item, f"Missing '{field}' in item creation response"
    # Types
    assert isinstance(item["id"], str)
    assert isinstance(item["title"], str)
    assert isinstance(item["owner_id"], str)
    # Optional description
    if description is not None:
        assert item.get("description") == description
    else:
        assert item.get("description") is None or isinstance(item.get("description"), str)
    return item


def _get_item(token: str, item_id: str) -> dict:
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)
    assert resp.status_code == 200, f"Get item failed: {resp.text}"
    return resp.json()


def test_create_and_retrieve_item():
    # ---- Arrange -----------------------------------------------------------
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"
    full_name = "Test User"

    user = _register_user(unique_email, password, full_name)
    token = _login(unique_email, password)

    title = "Test Item Title"
    description = "A description for the test item."

    # ---- Act ---------------------------------------------------------------
    created_item = _create_item(token, title, description)

    # ---- Assert ------------------------------------------------------------
    # Retrieve the same item
    fetched_item = _get_item(token, created_item["id"])

    # Compare all relevant fields
    assert fetched_item["id"] == created_item["id"], "Item ID mismatch"
    assert fetched_item["title"] == title, "Title mismatch"
    assert fetched_item.get("description") == description, "Description mismatch"
    assert fetched_item["owner_id"] == user["id"], "Owner ID mismatch"
