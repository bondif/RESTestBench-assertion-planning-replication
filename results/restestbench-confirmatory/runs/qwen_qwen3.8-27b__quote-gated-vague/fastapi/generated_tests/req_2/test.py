import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_create_and_retrieve_item():
    # Step 1: Login to get access token
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Create an item
    item_payload = {
        "title": "Test Item",
        "description": "A test item for verification"
    }
    create_response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers=headers
    )
    assert create_response.status_code == 200, f"Item creation failed: {create_response.text}"
    created_item = create_response.json()
    
    # Assert that the created item has the expected fields
    assert "id" in created_item, "Created item does not have an id"
    assert created_item["title"] == item_payload["title"], "Created item title does not match"
    assert created_item["description"] == item_payload["description"], "Created item description does not match"

    # Step 3: Retrieve the item by ID
    item_id = created_item["id"]
    retrieve_response = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers
    )
    assert retrieve_response.status_code == 200, f"Item retrieval failed: {retrieve_response.text}"
    retrieved_item = retrieve_response.json()

    # Step 4: Ensure the retrieved item matches the created one
    assert retrieved_item["id"] == created_item["id"], "Retrieved item ID does not match created item ID"
    assert retrieved_item["title"] == created_item["title"], "Retrieved item title does not match created item title"
    assert retrieved_item["description"] == created_item["description"], "Retrieved item description does not match created item description"
    assert retrieved_item["owner_id"] == created_item["owner_id"], "Retrieved item owner_id does not match created item owner_id"
