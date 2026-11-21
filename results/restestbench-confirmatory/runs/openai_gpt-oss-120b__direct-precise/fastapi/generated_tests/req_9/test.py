import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_item_deletion_flow():
    # 1. Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert "access_token" in login_json, "access_token missing in login response"
    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create an item
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {"title": "Test Item", "description": "Created by pytest"}
    create_resp = requests.post(create_item_url, json=item_payload, headers=auth_headers)
    assert create_resp.status_code == 200, f"Item creation failed: {create_resp.text}"
    item_json = create_resp.json()
    # Verify required fields in response
    for field in ("id", "title", "owner_id"):
        assert field in item_json, f"'{field}' not present in item creation response"
    assert item_json["title"] == item_payload["title"]
    item_id = item_json["id"]

    # 3. Delete the created item
    delete_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    delete_resp = requests.delete(delete_item_url, headers=auth_headers)
    assert delete_resp.status_code == 200, f"Item deletion failed: {delete_resp.text}"
    delete_json = delete_resp.json()
    assert "message" in delete_json, "Deletion response missing 'message'"
    assert delete_json["message"] == "Item deleted successfully"

    # 4. Verify the item is actually deleted
    get_resp = requests.get(delete_item_url, headers=auth_headers)
    assert get_resp.status_code == 404, (
        f"Expected 404 after deletion, got {get_resp.status_code}: {get_resp.text}"
    )
