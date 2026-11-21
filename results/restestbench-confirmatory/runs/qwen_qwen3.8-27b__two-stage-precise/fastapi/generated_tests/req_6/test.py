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
    
    # Assertion 1: Login returns 200
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    login_body = login_response.json()
    
    # Assertion 2: Login response contains non-empty access_token
    assert "access_token" in login_body, "Login response missing 'access_token'"
    assert login_body["access_token"], "Login response 'access_token' is empty"
    
    access_token = login_body["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # Step 2: Create a new item
    create_item_url = f"{BASE_URL}/api/v1/items/"
    create_item_data = {
        "title": "Original Title",
        "description": "Original Description"
    }
    create_response = requests.post(create_item_url, json=create_item_data, headers=headers)
    
    # Assertion 3: Item creation returns 200
    assert create_response.status_code == 200, f"Item creation failed with status {create_response.status_code}"
    
    create_body = create_response.json()
    
    # Assertion 4: Item creation response contains required fields
    assert "id" in create_body, "Item creation response missing 'id'"
    assert "owner_id" in create_body, "Item creation response missing 'owner_id'"
    assert "title" in create_body, "Item creation response missing 'title'"
    assert "description" in create_body, "Item creation response missing 'description'"
    
    # Assertion 5: Item creation response title matches input
    assert create_body["title"] == create_item_data["title"], "Item creation response title does not match input"
    
    # Assertion 6: Item creation response description matches input
    assert create_body["description"] == create_item_data["description"], "Item creation response description does not match input"
    
    item_id = create_body["id"]
    owner_id = create_body["owner_id"]
    
    # Step 3: Update the item
    update_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    update_item_data = {
        "title": "Updated Title",
        "description": "Updated Description"
    }
    update_response = requests.put(update_item_url, json=update_item_data, headers=headers)
    
    # Assertion 7: Item update returns 200
    assert update_response.status_code == 200, f"Item update failed with status {update_response.status_code}"
    
    update_body = update_response.json()
    
    # Assertion 8: Item update response title matches updated input
    assert update_body["title"] == update_item_data["title"], "Item update response title does not match updated input"
    
    # Assertion 9: Item update response description matches updated input
    assert update_body["description"] == update_item_data["description"], "Item update response description does not match updated input"
    
    # Assertion 10: Item update response id matches original item id
    assert update_body["id"] == item_id, "Item update response id does not match original item id"
    
    # Assertion 11: Item update response owner_id matches original item owner_id
    assert update_body["owner_id"] == owner_id, "Item update response owner_id does not match original item owner_id"
