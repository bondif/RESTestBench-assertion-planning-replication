import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
ITEM_URL_TEMPLATE = f"{BASE_URL}/api/v1/items/{{item_id}}"


def test_read_nonexistent_item_as_admin():
    # 1. Authenticate as superuser and obtain access token
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(LOGIN_URL, data=login_payload)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    login_json = login_response.json()
    assert "access_token" in login_json, "access_token missing in login response"
    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Attempt to read a non‑existent item
    nonexistent_id = str(uuid.uuid4())
    item_url = ITEM_URL_TEMPLATE.format(item_id=nonexistent_id)
    item_response = requests.get(item_url, headers=auth_headers)

    # 3. Verify the response matches the requirement
    assert item_response.status_code == 404, (
        f"Expected 404 for non‑existent item, got {item_response.status_code}"
    )
    try:
        body = item_response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")
    assert isinstance(body, dict), "Response JSON is not an object"
    assert "detail" in body, "Response JSON does not contain 'detail' field"
    assert body["detail"] == "Item not found", (
        f"Expected detail 'Item not found', got {body['detail']!r}"
    )
