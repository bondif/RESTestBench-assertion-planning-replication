import pytest
import requests


def test_superuser_create_and_update_item():
    base_url = "http://localhost:8000"
    
    # Step 1: Authenticate as superuser
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Set up auth headers
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Create a new item
    create_item_url = f"{base_url}/api/v1/items/"
    item_data = {
        "title": "Original Title",
        "description": "Original Description"
    }
    create_response = requests.post(create_item_url, json=item_data, headers=headers)
    assert create_response.status_code == 200, f"Item creation failed with status {create_response.status_code}: {create_response.text}"
    
    created_item = create_response.json()
    assert "id" in created_item, "Item ID not found in creation response"
    assert "owner_id" in created_item, "Owner ID not found in creation response"
    assert created_item["title"] == "Original Title", f"Title mismatch: expected 'Original Title', got '{created_item['title']}'"
    assert created_item["description"] == "Original Description", f"Description mismatch: expected 'Original Description', got '{created_item['description']}'"
    
    item_id = created_item["id"]
    owner_id = created_item["owner_id"]
    
    # Step 3: Update the item's title and description
    update_item_url = f"{base_url}/api/v1/items/{item_id}"
    update_data = {
        "title": "Updated Title",
        "description": "Updated Description"
    }
    update_response = requests.put(update_item_url, json=update_data, headers=headers)
    assert update_response.status_code == 200, f"Item update failed with status {update_response.status_code}: {update_response.text}"
    
    updated_item = update_response.json()
    
    # Verify the response body contains the updated title and description
    assert updated_item["title"] == "Updated Title", f"Updated title mismatch: expected 'Updated Title', got '{updated_item['title']}'"
    assert updated_item["description"] == "Updated Description", f"Updated description mismatch: expected 'Updated Description', got '{updated_item['description']}'"
    
    # Verify the item's id and owner_id match the original item
    assert updated_item["id"] == item_id, f"Item ID mismatch: expected '{item_id}', got '{updated_item['id']}'"
    assert updated_item["owner_id"] == owner_id, f"Owner ID mismatch: expected '{owner_id}', got '{updated_item['owner_id']}'"
