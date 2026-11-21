import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_superuser_create_and_list_items():
    # 1. Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not a JSON object"
    assert "access_token" in login_json, "access_token missing in login response"
    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create first item
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item1_payload = {"title": "Test Item 1", "description": "First test item"}
    create1_resp = requests.post(create_item_url, json=item1_payload, headers=auth_headers)
    assert create1_resp.status_code == 200, f"Create item 1 failed: {create1_resp.text}"
    item1_json = create1_resp.json()
    assert isinstance(item1_json, dict), "Create item 1 response is not a JSON object"
    for field in ("id", "title", "owner_id"):
        assert field in item1_json, f"Field '{field}' missing in item 1 response"
    assert item1_json["title"] == item1_payload["title"]

    # 3. Create second item
    item2_payload = {"title": "Test Item 2", "description": "Second test item"}
    create2_resp = requests.post(create_item_url, json=item2_payload, headers=auth_headers)
    assert create2_resp.status_code == 200, f"Create item 2 failed: {create2_resp.text}"
    item2_json = create2_resp.json()
    assert isinstance(item2_json, dict), "Create item 2 response is not a JSON object"
    for field in ("id", "title", "owner_id"):
        assert field in item2_json, f"Field '{field}' missing in item 2 response"
    assert item2_json["title"] == item2_payload["title"]

    # 4. Retrieve list of items
    list_resp = requests.get(create_item_url, headers=auth_headers)
    assert list_resp.status_code == 200, f"List items failed: {list_resp.text}"
    list_json = list_resp.json()
    assert isinstance(list_json, dict), "List items response is not a JSON object"
    assert "data" in list_json and "count" in list_json, "Missing 'data' or 'count' in list response"
    assert isinstance(list_json["data"], list), "'data' is not a list"
    assert isinstance(list_json["count"], int), "'count' is not an integer"
    assert list_json["count"] >= 2, "Item count is less than 2 after creation"

    # 5. Verify both created items are present
    titles_in_response = {item.get("title") for item in list_json["data"] if isinstance(item, dict)}
    assert item1_payload["title"] in titles_in_response, "First created item not found in list"
    assert item2_payload["title"] in titles_in_response, "Second created item not found in list"
