import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_delete_nonexistent_item_as_superuser():
    # Step 1: Login as superuser to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Structural precondition: login must succeed to proceed
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Step 2: Attempt to delete a non-existent item
    # Generate a random UUID that is highly unlikely to exist
    non_existent_id = str(uuid.uuid4())
    delete_url = f"{BASE_URL}/api/v1/items/{non_existent_id}"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    delete_response = requests.delete(delete_url, headers=headers)
    
    # Planned assertions
    # 1. The response status code is 404
    assert delete_response.status_code == 404, f"Expected status code 404, got {delete_response.status_code}"
    
    # 2. The response body contains a 'detail' field
    response_body = delete_response.json()
    assert "detail" in response_body, "Response body does not contain 'detail' field"
    
    # 3. The value of the 'detail' field is 'Item not found'
    assert response_body["detail"] == "Item not found", f"Expected detail 'Item not found', got '{response_body['detail']}'"
