import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_superuser_create_and_delete_item():
    # Step 1: Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assertion 1: Login returns 200
    assert login_response.status_code == 200, f"Expected 200, got {login_response.status_code}"
    
    login_json = login_response.json()
    
    # Assertion 2: Login response contains non-empty access_token
    assert "access_token" in login_json, "access_token not found in login response"
    access_token = login_json["access_token"]
    assert isinstance(access_token, str) and len(access_token) > 0, "access_token is empty or not a string"
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Create an item
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {
        "title": "Test Item for Deletion",
        "description": "This item will be deleted"
    }
    create_response = requests.post(create_item_url, json=item_payload, headers=headers)
    
    # Assertion 3: Item creation returns 200
    assert create_response.status_code == 200, f"Expected 200, got {create_response.status_code}"
    
    create_json = create_response.json()
    
    # Assertion 4: Item creation response contains valid UUID id
    assert "id" in create_json, "id not found in item creation response"
    item_id = create_json["id"]
    try:
        uuid.UUID(item_id)
    except ValueError:
        pytest.fail(f"Item id '{item_id}' is not a valid UUID")
    
    # Step 3: Delete the created item
    delete_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    delete_response = requests.delete(delete_item_url, headers=headers)
    
    # Assertion 5: Item deletion returns 200
    assert delete_response.status_code == 200, f"Expected 200, got {delete_response.status_code}"
    
    delete_json = delete_response.json()
    
    # Assertion 6: Deletion response contains exact message
    assert "message" in delete_json, "message not found in deletion response"
    assert delete_json["message"] == "Item deleted successfully", f"Expected 'Item deleted successfully', got '{delete_json['message']}'"
    
    # Step 4: Verify item is deleted by attempting to retrieve it
    get_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    get_response = requests.get(get_item_url, headers=headers)
    
    # Assertion 7: Retrieval of deleted item returns 404
    assert get_response.status_code == 404, f"Expected 404, got {get_response.status_code}"
