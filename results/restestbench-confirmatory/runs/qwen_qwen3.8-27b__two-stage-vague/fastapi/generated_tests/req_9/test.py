import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_admin_can_delete_item():
    # Step 1: Login as admin to obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Create a new item
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {
        "title": "Test Item for Deletion",
        "description": "This item will be deleted"
    }
    create_response = requests.post(create_item_url, json=item_payload, headers=headers)
    assert create_response.status_code == 200, f"Item creation failed with status {create_response.status_code}: {create_response.text}"
    
    item_data = create_response.json()
    assert "id" in item_data, "Item ID not found in creation response"
    item_id = item_data["id"]
    
    # Step 3: Delete the item
    delete_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    delete_response = requests.delete(delete_item_url, headers=headers)
    assert delete_response.status_code == 200, f"Item deletion failed with status {delete_response.status_code}: {delete_response.text}"
    
    # Step 4: Verify item is no longer retrievable
    read_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    read_response = requests.get(read_item_url, headers=headers)
    assert read_response.status_code == 404, f"Item still exists after deletion, got status {read_response.status_code}"
