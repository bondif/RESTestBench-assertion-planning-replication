import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_superuser_create_and_update_item():
    # Step 1: Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Create a new item
    create_item_url = f"{BASE_URL}/api/v1/items/"
    create_item_payload = {
        "title": "Original Title",
        "description": "Original Description"
    }
    create_response = requests.post(create_item_url, json=create_item_payload, headers=headers)
    assert create_response.status_code == 200, f"Item creation failed with status {create_response.status_code}"
    
    original_item = create_response.json()
    original_id = original_item["id"]
    original_owner_id = original_item["owner_id"]

    # Step 3: Update the item's title and description
    update_item_url = f"{BASE_URL}/api/v1/items/{original_id}"
    update_item_payload = {
        "title": "Updated Title",
        "description": "Updated Description"
    }
    update_response = requests.put(update_item_url, json=update_item_payload, headers=headers)

    # Assertions based on planned_assertions
    # 1. The update operation returns HTTP status code 200.
    assert update_response.status_code == 200, f"Update failed with status {update_response.status_code}"
    
    updated_item = update_response.json()
    
    # 2. The response body contains the updated title field matching the input.
    assert updated_item["title"] == "Updated Title", f"Title mismatch: expected 'Updated Title', got '{updated_item['title']}'"
    
    # 3. The response body contains the updated description field matching the input.
    assert updated_item["description"] == "Updated Description", f"Description mismatch: expected 'Updated Description', got '{updated_item['description']}'"
    
    # 4. The response body contains the item's id field matching the original item.
    assert updated_item["id"] == original_id, f"ID mismatch: expected '{original_id}', got '{updated_item['id']}'"
    
    # 5. The response body contains the item's owner_id field matching the original item.
    assert updated_item["owner_id"] == original_owner_id, f"Owner ID mismatch: expected '{original_owner_id}', got '{updated_item['owner_id']}'"
