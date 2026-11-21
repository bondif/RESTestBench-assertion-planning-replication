import pytest
import requests
import uuid


def test_update_nonexistent_item_returns_404():
    """
    Test that updating a non-existent item returns HTTP 404 with 'Item not found' detail.
    """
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
    assert "access_token" in token_data, "Login response missing 'access_token'"
    access_token = token_data["access_token"]
    
    # Step 2: Attempt to update a non-existent item
    # Generate a random UUID that is very unlikely to exist
    non_existent_item_id = str(uuid.uuid4())
    update_url = f"{base_url}/api/v1/items/{non_existent_item_id}"
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # ItemUpdate schema allows null for both title and description
    update_payload = {
        "title": "Updated Title",
        "description": "Updated Description"
    }
    
    update_response = requests.put(update_url, headers=headers, json=update_payload)
    
    # Step 3: Verify the response
    assert update_response.status_code == 404, f"Expected status 404, got {update_response.status_code}: {update_response.text}"
    
    response_body = update_response.json()
    assert "detail" in response_body, f"Response body missing 'detail' field: {response_body}"
    assert response_body["detail"] == "Item not found", f"Expected detail 'Item not found', got '{response_body['detail']}'"
