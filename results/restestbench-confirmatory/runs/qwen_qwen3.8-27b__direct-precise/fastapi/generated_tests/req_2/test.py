import pytest
import requests


def test_create_and_retrieve_item_as_superuser():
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
    
    # Set up auth header
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Create a new item
    create_item_url = f"{base_url}/api/v1/items/"
    item_payload = {
        "title": "Test Item Title",
        "description": "Test Item Description"
    }
    create_response = requests.post(create_item_url, json=item_payload, headers=headers)
    assert create_response.status_code == 200, f"Item creation failed with status {create_response.status_code}: {create_response.text}"
    
    created_item = create_response.json()
    assert "id" in created_item, "Created item does not have an id"
    assert "title" in created_item, "Created item does not have a title"
    assert "owner_id" in created_item, "Created item does not have an owner_id"
    
    # Verify the created item matches what we sent
    assert created_item["title"] == item_payload["title"], f"Title mismatch: expected {item_payload['title']}, got {created_item['title']}"
    assert created_item["description"] == item_payload["description"], f"Description mismatch: expected {item_payload['description']}, got {created_item['description']}"
    
    item_id = created_item["id"]
    owner_id = created_item["owner_id"]
    
    # Step 3: Retrieve the item by its ID
    retrieve_item_url = f"{base_url}/api/v1/items/{item_id}"
    retrieve_response = requests.get(retrieve_item_url, headers=headers)
    assert retrieve_response.status_code == 200, f"Item retrieval failed with status {retrieve_response.status_code}: {retrieve_response.text}"
    
    retrieved_item = retrieve_response.json()
    
    # Step 4: Verify that the returned item's fields exactly match those of the created item
    assert retrieved_item["id"] == item_id, f"ID mismatch: expected {item_id}, got {retrieved_item['id']}"
    assert retrieved_item["title"] == created_item["title"], f"Title mismatch: expected {created_item['title']}, got {retrieved_item['title']}"
    assert retrieved_item["description"] == created_item["description"], f"Description mismatch: expected {created_item['description']}, got {retrieved_item['description']}"
    assert retrieved_item["owner_id"] == owner_id, f"Owner ID mismatch: expected {owner_id}, got {retrieved_item['owner_id']}"
