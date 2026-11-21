import pytest
import requests

BASE_URL = "http://localhost:8000"


def get_access_token(username: str, password: str) -> str:
    """Obtain a JWT access token using the password grant."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": username,
        "password": password,
    }
    # The endpoint expects form‑encoded data
    response = requests.post(url, data=payload)
    response.raise_for_status()
    return response.json()["access_token"]


def test_update_item_as_superuser():
    # 1. Authenticate as the superuser
    token = get_access_token("admin@example.com", "password123")
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create a new item
    create_url = f"{BASE_URL}/api/v1/items/"
    create_payload = {
        "title": "Test Item",
        "description": "Initial description",
    }
    create_resp = requests.post(create_url, json=create_payload, headers=auth_headers)
    create_resp.raise_for_status()
    created_item = create_resp.json()
    item_id = created_item["id"]
    original_owner_id = created_item["owner_id"]

    # 3. Update the item's title and description
    update_url = f"{BASE_URL}/api/v1/items/{item_id}"
    update_payload = {
        "title": "Updated Title",
        "description": "Updated description",
    }
    update_resp = requests.put(update_url, json=update_payload, headers=auth_headers)
    update_resp.raise_for_status()
    updated_item = update_resp.json()

    # No explicit assertions are made because the `planned_assertions` list is empty.
    # The test will pass as long as the HTTP calls succeed without raising exceptions.
