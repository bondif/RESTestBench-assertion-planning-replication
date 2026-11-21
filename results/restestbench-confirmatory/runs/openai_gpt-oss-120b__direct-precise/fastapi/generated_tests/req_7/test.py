import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
UPDATE_ITEM_URL_TEMPLATE = f"{BASE_URL}/api/v1/items/{{item_id}}"


@pytest.mark.parametrize(
    "username,password",
    [("admin@example.com", "password123")],
)
def test_update_nonexistent_item_returns_404(username: str, password: str):
    # 1. Authenticate and obtain access token
    login_response = requests.post(
        LOGIN_URL,
        data={"username": username, "password": password},
        timeout=10,
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    login_json = login_response.json()
    assert "access_token" in login_json, "Missing access_token in login response"
    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Prepare a non‑existent item ID
    non_existent_id = str(uuid.uuid4())

    # 3. Attempt to update the non‑existent item
    update_payload = {"title": "Updated Title"}
    update_response = requests.put(
        UPDATE_ITEM_URL_TEMPLATE.format(item_id=non_existent_id),
        json=update_payload,
        headers=auth_headers,
        timeout=10,
    )

    # 4. Verify the response
    assert (
        update_response.status_code == 404
    ), f"Expected 404, got {update_response.status_code}: {update_response.text}"
    response_json = update_response.json()
    assert (
        "detail" in response_json
    ), f"'detail' field missing in response: {response_json}"
    assert (
        response_json["detail"] == "Item not found"
    ), f"Unexpected detail message: {response_json['detail']}"
