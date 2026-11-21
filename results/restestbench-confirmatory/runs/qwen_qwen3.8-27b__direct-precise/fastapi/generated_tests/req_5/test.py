import pytest
import requests


def test_superuser_create_and_list_items():
    base_url = "http://localhost:8000"
    
    # Step 1: Authenticate as superuser to obtain access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Response does not contain access_token"
    access_token = token_data["access_token"]
    assert isinstance(access_token, str) and len(access_token) > 0, "Access token is empty or not a string"
    
    # Set up auth header
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Create two items
    items_url = f"{base_url}/api/v1/items/"
    
    # Create first item
    item1_data = {
        "title": "Test Item 1",
        "description": "This is the first test item"
    }
    create_item1_response = requests.post(items_url, json=item1_data, headers=headers)
    assert create_item1_response.status_code == 200, f"Failed to create item 1 with status {create_item1_response.status_code}: {create_item1_response.text}"
    
    item1 = create_item1_response.json()
    assert "id" in item1, "Created item 1 does not have an id"
    assert "title" in item1, "Created item 1 does not have a title"
    assert item1["title"] == "Test Item 1", f"Item 1 title mismatch: expected 'Test Item 1', got '{item1['title']}'"
    assert "owner_id" in item1, "Created item 1 does not have an owner_id"
    
    # Create second item
    item2_data = {
        "title": "Test Item 2",
        "description": "This is the second test item"
    }
    create_item2_response = requests.post(items_url, json=item2_data, headers=headers)
    assert create_item2_response.status_code == 200, f"Failed to create item 2 with status {create_item2_response.status_code}: {create_item2_response.text}"
    
    item2 = create_item2_response.json()
    assert "id" in item2, "Created item 2 does not have an id"
    assert "title" in item2, "Created item 2 does not have a title"
    assert item2["title"] == "Test Item 2", f"Item 2 title mismatch: expected 'Test Item 2', got '{item2['title']}'"
    assert "owner_id" in item2, "Created item 2 does not have an owner_id"
    
    # Step 3: Retrieve the list of items
    list_response = requests.get(items_url, headers=headers)
    assert list_response.status_code == 200, f"Failed to list items with status {list_response.status_code}: {list_response.text}"
    
    list_data = list_response.json()
    assert "data" in list_data, "Response does not contain 'data' field"
    assert "count" in list_data, "Response does not contain 'count' field"
    
    items_list = list_data["data"]
    assert isinstance(items_list, list), "'data' field is not a list"
    assert len(items_list) >= 2, f"Expected at least 2 items, got {len(items_list)}"
    
    # Verify that the two created items are in the list
    item_ids_in_list = [item["id"] for item in items_list]
    assert item1["id"] in item_ids_in_list, f"Item 1 with id {item1['id']} not found in the list"
    assert item2["id"] in item_ids_in_list, f"Item 2 with id {item2['id']} not found in the list"
    
    # Verify titles are present
    item_titles_in_list = [item["title"] for item in items_list]
    assert "Test Item 1" in item_titles_in_list, "Item 1 title 'Test Item 1' not found in the list"
    assert "Test Item 2" in item_titles_in_list, "Item 2 title 'Test Item 2' not found in the list"
    
    # Verify count is consistent
    assert list_data["count"] >= 2, f"Expected count >= 2, got {list_data['count']}"
