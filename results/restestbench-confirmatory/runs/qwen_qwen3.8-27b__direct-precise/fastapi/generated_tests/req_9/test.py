import pytest
import requests


def test_superuser_create_and_delete_item():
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
    
    # Step 2: Create an item
    create_item_url = f"{base_url}/api/v1/items/"
    item_data = {
        "title": "Test Item for Deletion",
        "description": "This item will be deleted in the test"
    }
    create_response = requests.post(create_item_url, json=item_data, headers=headers)
    assert create_response.status_code == 200, f"Item creation failed with status {create_response.status_code}: {create_response.text}"
    
    item_data_response = create_response.json()
    assert "id" in item_data_response, "Item ID not found in creation response"
    item_id = item_data_response["id"]
    assert "title" in item_data_response, "Item title not found in creation response"
    assert item_data_response["title"] == "Test Item for Deletion"
    
    # Step 3: Delete the created item
    delete_item_url = f"{base_url}/api/v1/items/{item_id}"
    delete_response = requests.delete(delete_item_url, headers=headers)
    assert delete_response.status_code == 200, f"Item deletion failed with status {delete_response.status_code}: {delete_response.text}"
    
    delete_data = delete_response.json()
    assert "message" in delete_data, "Message not found in deletion response"
    assert delete_data["message"] == "Item deleted successfully", f"Unexpected deletion message: {delete_data['message']}"
    
    # Step 4: Verify the item was actually deleted by attempting to retrieve it
    get_item_url = f"{base_url}/api/v1/items/{item_id}"
    get_response = requests.get(get_item_url, headers=headers)
    assert get_response.status_code == 404, f"Expected 404 for deleted item, but got {get_response.status_code}: {get_response.text}"
