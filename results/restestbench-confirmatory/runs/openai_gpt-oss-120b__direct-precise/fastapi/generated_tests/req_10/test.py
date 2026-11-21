import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
DELETE_ITEM_URL_TEMPLATE = f"{BASE_URL}/api/v1/items/{{item_id}}"


def test_delete_nonexistent_item_as_superuser():
    # Step 1: Obtain access token for superuser
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(LOGIN_URL, data=login_payload)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    assert "access_token" in token_data, "Missing access_token in login response"
    access_token = token_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Attempt to delete a non‑existent item
    nonexistent_id = str(uuid.uuid4())
    delete_url = DELETE_ITEM_URL_TEMPLATE.format(item_id=nonexistent_id)
    delete_response = requests.delete(delete_url, headers=auth_headers)

    # Step 3: Verify the response
    assert delete_response.status_code == 404, (
        f"Expected 404 for non‑existent item, got {delete_response.status_code}: "
        f"{delete_response.text}"
    )
    json_body = delete_response.json()
    assert isinstance(json_body, dict), "Response body is not a JSON object"
    assert "detail" in json_body, "Response JSON missing 'detail' field"
    assert json_body["detail"] == "Item not found", (
        f"Unexpected detail message: {json_body['detail']}"
    )
