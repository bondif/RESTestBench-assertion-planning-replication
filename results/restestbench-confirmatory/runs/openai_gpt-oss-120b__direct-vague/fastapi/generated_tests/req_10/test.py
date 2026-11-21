import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
DELETE_ITEM_URL_TEMPLATE = f"{BASE_URL}/api/v1/items/{{item_id}}"


@pytest.fixture(scope="module")
def admin_token():
    """Obtain an access token for the admin user."""
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    # The token endpoint expects form‑encoded data
    response = requests.post(LOGIN_URL, data=payload)
    assert response.status_code == 200, f"Login failed: {response.text}"
    json_body = response.json()
    assert "access_token" in json_body, "Token not present in login response"
    return json_body["access_token"]


def test_delete_nonexistent_item_admin(admin_token):
    """Delete a non‑existing item and verify the API reports 'Item not found'."""
    # Use a UUID that is extremely unlikely to exist
    nonexistent_id = "00000000-0000-0000-0000-000000000000"
    delete_url = DELETE_ITEM_URL_TEMPLATE.format(item_id=nonexistent_id)

    headers = {"Authorization": f"Bearer {admin_token}"}
    response = requests.delete(delete_url, headers=headers)

    # The API should respond with a 404 status code for a missing resource
    assert response.status_code == 404, (
        f"Expected status code 404, got {response.status_code}. "
        f"Response body: {response.text}"
    )

    # The response body should be JSON containing a clear error message
    try:
        json_body = response.json()
    except ValueError:
        pytest.fail(f"Response is not valid JSON: {response.text}")

    # FastAPI typically returns {"detail": "..."} for errors
    assert "detail" in json_body, "Missing 'detail' key in error response"
    detail_msg = json_body["detail"]
    assert isinstance(detail_msg, str), "'detail' should be a string"
    assert "Item not found" in detail_msg, (
        f"Error message does not contain expected text. Got: {detail_msg}"
    )
