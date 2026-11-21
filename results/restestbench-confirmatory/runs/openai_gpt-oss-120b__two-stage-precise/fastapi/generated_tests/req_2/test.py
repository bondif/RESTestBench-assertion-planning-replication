import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_create_and_get_item():
    # 1. Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_data)
    # Structural precondition: the response must contain an access token
    login_json = login_resp.json()
    assert "access_token" in login_json
    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create a new item
    create_item_url = f"{BASE_URL}/api/v1/items/"
    new_item = {
        "title": "Test Item",
        "description": "A description for testing",
    }
    create_resp = requests.post(create_item_url, json=new_item, headers=auth_headers)
    created_json = create_resp.json()
    # Structural precondition: the created item must contain the expected fields
    for field in ("id", "title", "owner_id"):
        assert field in created_json

    # 3. Retrieve the item by its ID
    item_id = created_json["id"]
    get_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    get_resp = requests.get(get_item_url, headers=auth_headers)
    # Ensure the request succeeded (status code in the 2xx range)
    assert get_resp.ok
    retrieved_json = get_resp.json()
    # Structural precondition: the retrieved item must contain the same fields
    for field in ("id", "title", "owner_id"):
        assert field in retrieved_json
