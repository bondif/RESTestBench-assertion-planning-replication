import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_delete_item_as_admin():
    # Login as admin
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Create an item to delete
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item_data = {
        "title": "Test Item for Deletion",
        "description": "This item will be deleted"
    }
    create_response = requests.post(create_item_url, json=item_data, headers=headers)
    assert create_response.status_code == 200, f"Failed to create item: {create_response.text}"
    
    item = create_response.json()
    item_id = item["id"]

    # Delete the item
    delete_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    delete_response = requests.delete(delete_item_url, headers=headers)
    
    # Assert that deleting an item as an admin should succeed
    assert delete_response.status_code == 200, f"Failed to delete item: {delete_response.text}"
