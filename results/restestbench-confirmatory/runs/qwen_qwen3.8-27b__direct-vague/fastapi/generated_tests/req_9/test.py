import requests
import pytest

BASE_URL = "http://localhost:8000"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"


def test_delete_item_as_admin():
    """
    Test that an admin user can successfully delete an item.
    
    Steps:
    1. Login as admin to get access token
    2. Create a new item
    3. Delete the created item
    4. Verify the item is deleted (GET should return 404)
    """
    # Step 1: Login as admin
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD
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
    
    # Step 2: Create a new item
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item_data = {
        "title": "Test Item for Deletion",
        "description": "This item will be deleted"
    }
    create_response = requests.post(create_item_url, json=item_data, headers=headers)
    assert create_response.status_code == 200, f"Failed to create item: {create_response.text}"
    
    item = create_response.json()
    assert "id" in item, "Item ID not found in response"
    assert "title" in item, "Item title not found in response"
    assert item["title"] == "Test Item for Deletion", "Item title mismatch"
    item_id = item["id"]
    
    # Step 3: Delete the item
    delete_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    delete_response = requests.delete(delete_item_url, headers=headers)
    assert delete_response.status_code == 200, f"Failed to delete item: {delete_response.text}"
    
    delete_data = delete_response.json()
    assert "message" in delete_data, "Message not found in delete response"
    
    # Step 4: Verify the item is deleted by trying to GET it
    get_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    get_response = requests.get(get_item_url, headers=headers)
    assert get_response.status_code == 404, f"Item should be deleted but GET returned {get_response.status_code}"
