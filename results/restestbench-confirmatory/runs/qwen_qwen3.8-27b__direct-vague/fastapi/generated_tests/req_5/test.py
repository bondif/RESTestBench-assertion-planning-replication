import pytest
import requests
import uuid


BASE_URL = "http://localhost:8000"


def test_create_two_items_and_fetch_all():
    """
    Test that creates two items, then fetches all items and confirms
    the created items appear in the response.
    """
    # Step 1: Login to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Create first item
    item1_title = f"Test Item 1 {uuid.uuid4().hex[:8]}"
    item1_description = "First test item description"
    
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item1_payload = {
        "title": item1_title,
        "description": item1_description
    }
    
    create_item1_response = requests.post(create_item_url, json=item1_payload, headers=headers)
    assert create_item1_response.status_code == 200, f"Failed to create item 1: {create_item1_response.text}"
    
    item1_data = create_item1_response.json()
    assert "id" in item1_data, "Item 1 ID not found in response"
    assert "title" in item1_data, "Item 1 title not found in response"
    assert item1_data["title"] == item1_title, f"Item 1 title mismatch: expected {item1_title}, got {item1_data['title']}"
    assert "owner_id" in item1_data, "Item 1 owner_id not found in response"
    
    item1_id = item1_data["id"]
    
    # Step 3: Create second item
    item2_title = f"Test Item 2 {uuid.uuid4().hex[:8]}"
    item2_description = "Second test item description"
    
    item2_payload = {
        "title": item2_title,
        "description": item2_description
    }
    
    create_item2_response = requests.post(create_item_url, json=item2_payload, headers=headers)
    assert create_item2_response.status_code == 200, f"Failed to create item 2: {create_item2_response.text}"
    
    item2_data = create_item2_response.json()
    assert "id" in item2_data, "Item 2 ID not found in response"
    assert "title" in item2_data, "Item 2 title not found in response"
    assert item2_data["title"] == item2_title, f"Item 2 title mismatch: expected {item2_title}, got {item2_data['title']}"
    assert "owner_id" in item2_data, "Item 2 owner_id not found in response"
    
    item2_id = item2_data["id"]
    
    # Step 4: Fetch all items
    fetch_items_url = f"{BASE_URL}/api/v1/items/"
    fetch_items_response = requests.get(fetch_items_url, headers=headers)
    assert fetch_items_response.status_code == 200, f"Failed to fetch items: {fetch_items_response.text}"
    
    items_data = fetch_items_response.json()
    assert "data" in items_data, "Data field not found in items response"
    assert "count" in items_data, "Count field not found in items response"
    
    items_list = items_data["data"]
    assert isinstance(items_list, list), "Items data should be a list"
    
    # Step 5: Verify both created items appear in the fetched list
    item_ids_in_response = [item["id"] for item in items_list]
    
    assert item1_id in item_ids_in_response, f"Item 1 (id={item1_id}) not found in fetched items"
    assert item2_id in item_ids_in_response, f"Item 2 (id={item2_id}) not found in fetched items"
    
    # Verify the titles match as well
    item_titles_in_response = [item["title"] for item in items_list]
    assert item1_title in item_titles_in_response, f"Item 1 title '{item1_title}' not found in fetched items"
    assert item2_title in item_titles_in_response, f"Item 2 title '{item2_title}' not found in fetched items"
    
    # Verify count is at least 2 (since we created 2 items)
    assert items_data["count"] >= 2, f"Expected count >= 2, got {items_data['count']}"
    
    # Verify each item has the required fields
    for item in items_list:
        assert "id" in item, "Item missing 'id' field"
        assert "title" in item, "Item missing 'title' field"
        assert "owner_id" in item, "Item missing 'owner_id' field"
        assert isinstance(item["id"], str), "Item id should be a string"
        assert isinstance(item["title"], str), "Item title should be a string"
        assert isinstance(item["owner_id"], str), "Item owner_id should be a string"
