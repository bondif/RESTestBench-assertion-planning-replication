import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": "Test User"},
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    data = resp.json()
    assert isinstance(data, dict)
    assert "email" in data and "id" in data
    assert data["email"] == email
    return data


def _login(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data
    return token_data["access_token"]


def _create_item(token: str, title: str, description: str | None = None) -> dict:
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200, f"Create item failed: {resp.text}"
    item = resp.json()
    assert isinstance(item, dict)
    for field in ("id", "title", "owner_id"):
        assert field in item
    assert item["title"] == title
    return item


def _list_items(token: str) -> dict:
    resp = requests.get(
        f"{BASE_URL}/api/v1/items/",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200, f"List items failed: {resp.text}"
    data = resp.json()
    assert isinstance(data, dict)
    assert "data" in data and "count" in data
    assert isinstance(data["data"], list)
    assert isinstance(data["count"], int)
    return data


def test_create_two_items_and_verify_presence():
    # ----- Arrange ---------------------------------------------------------
    unique_email = f"test_{uuid.uuid4()}@example.com"
    password = "StrongPass123!"

    # Register and obtain auth token
    _register_user(unique_email, password)
    token = _login(unique_email, password)

    # ----- Act -------------------------------------------------------------
    # Create first item
    title1 = f"Item-{uuid.uuid4()}"
    description1 = "First test item"
    item1 = _create_item(token, title1, description1)

    # Create second item
    title2 = f"Item-{uuid.uuid4()}"
    description2 = "Second test item"
    item2 = _create_item(token, title2, description2)

    # Retrieve all items
    items_response = _list_items(token)

    # ----- Assert -----------------------------------------------------------
    ids_returned = {itm["id"] for itm in items_response["data"] if "id" in itm}
    titles_returned = {itm["title"] for itm in items_response["data"] if "title" in itm}

    assert item1["id"] in ids_returned, "First created item not found in list"
    assert item2["id"] in ids_returned, "Second created item not found in list"
    assert title1 in titles_returned, "First created item's title not found in list"
    assert title2 in titles_returned, "Second created item's title not found in list"
