import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def test_update_nonexistent_item_returns_404():
    # Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Prepare headers for authenticated request
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Use a non-existent item ID (random UUID)
    non_existent_id = str(uuid.uuid4())
    update_url = f"{BASE_URL}/api/v1/items/{non_existent_id}"
    
    # Prepare update payload
    update_payload = {
        "title": "Updated Title",
        "description": "Updated Description"
    }
    
    # Attempt to update the non-existent item
    update_response = requests.put(update_url, json=update_payload, headers=headers)
    
    # Assertions based on planned_assertions
    assert update_response.status_code == 404, f"Expected status code 404, but got {update_response.status_code}"
    
    response_body = update_response.json()
    assert "detail" in response_body, "Response body does not contain 'detail' field"
    assert response_body["detail"] == "Item not found", f"Expected 'detail' to be 'Item not found', but got '{response_body['detail']}'"
