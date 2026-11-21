import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_create_and_retrieve_item():
    # Authenticate as superuser
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
            "grant_type": "password"
        }
    )
    assert login_response.status_code == 200
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Create a new item
    item_payload = {
        "title": "Test Item",
        "description": "A test item description"
    }
    create_response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers=headers
    )
    assert create_response.status_code == 200
    created_item = create_response.json()

    # Retrieve the item by its ID
    item_id = created_item["id"]
    retrieve_response = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers
    )

    # Assertions based on planned_assertions
    assert retrieve_response.status_code == 200
    retrieved_item = retrieve_response.json()
    assert retrieved_item["title"] == created_item["title"]
    assert retrieved_item["description"] == created_item["description"]
    assert retrieved_item["id"] == created_item["id"]
    assert retrieved_item["owner_id"] == created_item["owner_id"]
