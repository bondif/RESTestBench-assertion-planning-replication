import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_delete_nonexistent_item_returns_404_with_message():
    # Step 1: Login to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Step 2: Generate a non-existent UUID
    nonexistent_id = str(uuid.uuid4())
    
    # Step 3: Attempt to delete the non-existent item
    delete_url = f"{BASE_URL}/api/v1/items/{nonexistent_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    delete_response = requests.delete(delete_url, headers=headers)
    
    # Assertions based on planned_assertions
    # 1. DELETE /api/v1/items/{id} with a non-existent item ID returns a 404 status code
    assert delete_response.status_code == 404, f"Expected 404, got {delete_response.status_code}"
    
    # 2. The response body from DELETE /api/v1/items/{id} with a non-existent item ID contains the message 'Item not found'
    response_body = delete_response.json()
    assert "detail" in response_body, "Response body missing 'detail' field"
    assert response_body["detail"] == "Item not found", f"Expected 'Item not found', got '{response_body['detail']}'"
