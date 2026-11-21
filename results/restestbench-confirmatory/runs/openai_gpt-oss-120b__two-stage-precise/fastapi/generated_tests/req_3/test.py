import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_get_nonexistent_item_as_superuser():
    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(login_url, data=login_payload)
    assert login_response.status_code == 200, "Login failed"

    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token, "No access token returned"

    # Step 2: Attempt to read a non‑existent item
    nonexistent_item_id = "00000000-0000-0000-0000-000000000000"
    item_url = f"{BASE_URL}/api/v1/items/{nonexistent_item_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    item_response = requests.get(item_url, headers=headers)

    # Assertions as specified in the requirement
    assert item_response.status_code == 404
    json_body = item_response.json()
    assert json_body.get("detail") == "Item not found"
