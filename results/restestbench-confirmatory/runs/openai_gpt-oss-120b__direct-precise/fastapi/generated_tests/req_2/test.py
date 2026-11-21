import uuid

import pytest
import requests


def test_admin_create_and_retrieve_item():
    base_url = "http://localhost:8000"

    # ---- Authenticate as superuser ----
    login_response = requests.post(
        f"{base_url}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    login_json = login_response.json()
    assert isinstance(login_json, dict)
    assert "access_token" in login_json, "access_token missing in login response"
    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # ---- Create a new item ----
    title = f"Test Item {uuid.uuid4()}"
    description = "Integration test item description"
    create_response = requests.post(
        f"{base_url}/api/v1/items/",
        json={"title": title, "description": description},
        headers=auth_headers,
    )
    assert create_response.status_code == 200, f"Item creation failed: {create_response.text}"
    created_item = create_response.json()
    assert isinstance(created_item, dict)

    # Verify response structure and values
    for field in ("title", "description", "id", "owner_id"):
        assert field in created_item, f"Field '{field}' missing in create response"
    assert created_item["title"] == title
    assert created_item["description"] == description
    assert isinstance(created_item["id"], str), "Item 'id' is not a string"
    assert isinstance(created_item["owner_id"], str), "Item 'owner_id' is not a string"

    # ---- Retrieve the item by ID ----
    get_response = requests.get(
        f"{base_url}/api/v1/items/{created_item['id']}",
        headers=auth_headers,
    )
    assert get_response.status_code == 200, f"Get item failed: {get_response.text}"
    fetched_item = get_response.json()
    assert isinstance(fetched_item, dict)

    # Verify fetched item matches the created one exactly
    assert fetched_item == created_item, "Fetched item does not match the created item"
