```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup_user(email: str, password: str) -> dict:
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": "Test User"},
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    return resp.json()


def _login(email: str, password: str) -> str:
    """Obtain an access token using the password‑grant flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert "access_token" in data, "access_token missing in login response"
    return data["access_token"]


def _create_item(token: str, title: str, description: str | None = None) -> dict:
    """Create a single item."""
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200, f"Item creation failed: {resp.text}"
    item = resp.json()
    # ItemPublic schema assertions
    assert "id" in item and isinstance(item["id"], str), "Missing or invalid id"
    assert "title" in item and item["title"] == title, "Title mismatch"
    assert "owner_id" in item and isinstance(item["owner_id"], str), "Missing owner_id"
    return item


def _list_items(token: str) -> dict:
    """Retrieve the list of items."""
    resp = requests.get(
        f"{BASE_URL}/api/v1/items/",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200, f"Listing items failed: {resp.text}"
    data = resp.json()
    # ItemsPublic schema assertions
    assert "data" in data and isinstance(data["data"], list), "Missing data array"
    assert "count" in data and isinstance(data["count"], int), "Missing count"
    return data


def test_create_two_items_and_verify_presence():
    # ---------- Arrange ----------
    # 1. Create a unique user for the test run
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    password = "Password123!"
    _signup_user(unique_email, password)

    # 2. Log in to obtain a bearer token
    token = _login(unique_email, password)

    # 3. Define two distinct items
    item1_title = f"Item One {uuid.uuid4().hex}"
    item2_title = f"Item Two {uuid.uuid4().hex}"
    item1_desc = "First test item"
    item2_desc = "Second test item"

    # ---------- Act ----------
    # Create the first item
    item1 = _create_item(token, title=item1_title, description=item1_desc)

    # Create the second item
    item2 = _create_item(token, title=item2_title, description=item2_desc)

    # Retrieve the full list of items
    items_list = _list_items(token)

    # ---------- Assert ----------
    # Ensure both created items appear in the returned data
    ids_returned = {itm["id"] for itm in items_list["data"]}

    assert item1["id"] in ids_returned, "First created item not found in list"
    assert item2["id"] in ids_returned, "Second created item not found in list"

    # Verify that the titles match for the located items
    def find_item_by_id(item_id: str) -> dict | None:
        for itm in items_list["data"]:
            if itm["
