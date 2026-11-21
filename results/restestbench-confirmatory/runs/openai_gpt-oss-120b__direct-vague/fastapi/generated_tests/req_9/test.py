import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_admin_can_delete_item():
    # 1. Authenticate as admin and obtain access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not a JSON object"
    assert "access_token" in login_json, "access_token missing in login response"
    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create a new item
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={"title": "Test Item", "description": "Created by pytest"},
        headers=auth_headers,
    )
    assert create_resp.status_code == 200, f"Item creation failed: {create_resp.text}"
    item = create_resp.json()
    assert isinstance(item, dict), "Item creation response is not a JSON object"
    for field in ("id", "title", "owner_id"):
        assert field in item, f"Field '{field}' missing in created item"
    assert item["title"] == "Test Item", "Created item title mismatch"
    item_id = item["id"]

    # 3. Delete the created item
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=auth_headers,
    )
    assert delete_resp.status_code == 200, f"Item deletion failed: {delete_resp.text}"
    delete_json = delete_resp.json()
    assert isinstance(delete_json, dict), "Delete response is not a JSON object"
    assert "message" in delete_json, "Delete response missing 'message' field"
    assert isinstance(delete_json["message"], str), "'message' field is not a string"

    # 4. Verify the item no longer exists (optional sanity check)
    get_resp = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=auth_headers,
    )
    # The spec does not define a 404 response, but a non‑200 indicates the item is gone
    assert get_resp.status_code != 200, "Deleted item is still accessible"
