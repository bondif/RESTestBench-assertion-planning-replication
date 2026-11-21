import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_update_item_as_superuser():
    # 1. Authenticate as superuser
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    # Structural precondition: login response must contain an access token
    login_json = login_resp.json()
    assert "access_token" in login_json
    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create a new item
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={"title": "initial title", "description": "initial description"},
        headers=auth_headers,
    )
    # Structural precondition: creation response must contain id and owner_id
    create_json = create_resp.json()
    assert "id" in create_json
    assert "owner_id" in create_json
    item_id = create_json["id"]
    original_owner_id = create_json["owner_id"]

    # 3. Update the item's title and description
    update_payload = {"title": "updated title", "description": "updated description"}
    update_resp = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        json=update_payload,
        headers=auth_headers,
    )
    # Minimal structural check: response should contain the same id and owner_id
    update_json = update_resp.json()
    assert update_json.get("id") == item_id
    assert update_json.get("owner_id") == original_owner_id
