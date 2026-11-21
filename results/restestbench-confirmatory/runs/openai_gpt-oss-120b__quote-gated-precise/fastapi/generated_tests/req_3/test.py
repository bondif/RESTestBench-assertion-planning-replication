import pytest
import requests

BASE_URL = "http://localhost:8000"


def get_admin_token():
    """Obtain an access token for the superuser."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(login_url, data=payload)
    response.raise_for_status()
    return response.json()["access_token"]


def test_read_nonexistent_item_as_admin():
    # Arrange: get a valid admin token
    token = get_admin_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Act: attempt to read an item that does not exist
    nonexistent_id = "00000000-0000-0000-0000-000000000000"
    item_url = f"{BASE_URL}/api/v1/items/{nonexistent_id}"
    response = requests.get(item_url, headers=headers)

    # Assert: the API returns 404 with the expected detail message
    assert response.status_code == 404
    json_body = response.json()
    assert "detail" in json_body
    assert json_body["detail"] == "Item not found"
