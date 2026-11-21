import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _is_valid_uuid(value: str) -> bool:
    try:
        uuid.UUID(value)
        return True
    except (ValueError, AttributeError, TypeError):
        return False


def test_superuser_can_create_and_update_item():
    # 1. Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_data)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert "access_token" in login_json, "access_token missing in login response"
    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create a new item
    create_url = f"{BASE_URL}/api/v1/items/"
    create_payload = {
        "title": "Test Item",
        "description": "Initial description",
    }
    create_resp = requests.post(create_url, json=create_payload, headers=auth_headers)
    assert create_resp.status_code == 200, f"Item creation failed: {create_resp.text}"
    item = create_resp.json()
    # Validate response structure and types
    for field in ("id", "owner_id", "title"):
        assert field in item, f"'{field}' missing in create response"
    assert isinstance(item["title"], str)
    assert isinstance(item["id"], str) and _is_valid_uuid(item["id"])
    assert isinstance(item["owner_id"], str) and _is_valid_uuid(item["owner_id"])
    # description may be None or str
    assert "description" in item
    assert item["description"] == create_payload["description"]

    original_id = item["id"]
    original_owner_id = item["owner_id"]

    # 3. Update the item's title and description
    update_url = f"{BASE_URL}/api/v1/items/{original_id}"
    update_payload = {
        "title": "Updated Title",
        "description": "Updated description",
    }
    update_resp = requests.put(update_url, json=update_payload, headers=auth_headers)
    assert update_resp.status_code == 200, f"Item update failed: {update_resp.text}"
    updated_item = update_resp.json()

    # 4. Verify update response
    # Status code already asserted
    # Check that id and owner_id are unchanged
    assert updated_item.get("id") == original_id, "Item ID changed after update"
    assert updated_item.get("owner_id") == original_owner_id, "Owner ID changed after update"
    # Check that title and description are updated
    assert updated_item.get("title") == update_payload["title"], "Title not updated correctly"
    assert updated_item.get("description") == update_payload["description"], "Description not updated correctly"
    # Validate types again
    assert isinstance(updated_item["title"], str)
    assert isinstance(updated_item["description"], str)
    assert isinstance(updated_item["id"], str) and _is_valid_uuid(updated_item["id"])
    assert isinstance(updated_item["owner_id"], str) and _is_valid_uuid(updated_item["owner_id"])
