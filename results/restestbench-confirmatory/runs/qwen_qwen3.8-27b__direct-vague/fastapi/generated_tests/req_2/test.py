import pytest
import requests
import uuid


BASE_URL = "http://localhost:8000"


def test_create_and_retrieve_item():
    """
    Test that creating an item and then retrieving it returns the same item.
    """
    # Step 1: Login to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Set up headers for authenticated requests
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Create a new item
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item_data = {
        "title": "Test Item for Create and Retrieve",
        "description": "This is a test item to verify create and retrieve functionality"
    }
    
    create_response = requests.post(create_item_url, json=item_data, headers=headers)
    assert create_response.status_code == 200, f"Create item failed with status {create_response.status_code}: {create_response.text}"
    
    created_item = create_response.json()
    
    # Verify the created item has the expected structure
    assert "id" in created_item, "Created item does not have an id"
    assert "title" in created_item, "Created item does not have a title"
    assert "owner_id" in created_item, "Created item does not have an owner_id"
    
    # Verify the title matches what we sent
    assert created_item["title"] == item_data["title"], f"Title mismatch: expected {item_data['title']}, got {created_item['title']}"
    
    # Verify the description matches what we sent
    if "description" in item_data:
        assert created_item.get("description") == item_data["description"], \
            f"Description mismatch: expected {item_data['description']}, got {created_item.get('description')}"
    
    item_id = created_item["id"]
    
    # Step 3: Retrieve the item by ID
    retrieve_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    retrieve_response = requests.get(retrieve_item_url, headers=headers)
    assert retrieve_response.status_code == 200, f"Retrieve item failed with status {retrieve_response.status_code}: {retrieve_response.text}"
    
    retrieved_item = retrieve_response.json()
    
    # Verify the retrieved item matches the created item
    assert retrieved_item["id"] == created_item["id"], f"ID mismatch: expected {created_item['id']}, got {retrieved_item['id']}"
    assert retrieved_item["title"] == created_item["title"], f"Title mismatch: expected {created_item['title']}, got {retrieved_item['title']}"
    assert retrieved_item["owner_id"] == created_item["owner_id"], f"Owner ID mismatch: expected {created_item['owner_id']}, got {retrieved_item['owner_id']}"
    
    # Verify description matches
    if "description" in created_item:
        assert retrieved_item.get("description") == created_item.get("description"), \
            f"Description mismatch: expected {created_item.get('description')}, got {retrieved_item.get('description')}"
    
    # Step 4: Clean up - delete the item
    delete_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    delete_response = requests.delete(delete_item_url, headers=headers)
    assert delete_response.status_code == 200, f"Delete item failed with status {delete_response.status_code}: {delete_response.text}"
