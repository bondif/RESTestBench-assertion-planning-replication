import pytest
import requests
import uuid


def test_update_non_existing_item_fails_with_item_not_found():
    """
    Test that updating a non-existing item fails with an item-not-found error.
    """
    base_url = "http://localhost:8000"
    
    # First, we need to get an access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # If login fails with the default admin, try to register a new user
    if login_response.status_code != 200:
        # Register a new user
        signup_url = f"{base_url}/api/v1/users/signup"
        signup_data = {
            "email": "test_user@example.com",
            "password": "testpass123",
            "full_name": "Test User"
        }
        signup_response = requests.post(signup_url, json=signup_data)
        
        if signup_response.status_code == 200:
            # Login with the new user
            login_data = {
                "username": "test_user@example.com",
                "password": "testpass123"
            }
            login_response = requests.post(login_url, data=login_data)
    
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Set up authentication headers
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Generate a random UUID that is very unlikely to exist
    non_existing_item_id = str(uuid.uuid4())
    
    # Try to update the non-existing item
    update_url = f"{base_url}/api/v1/items/{non_existing_item_id}"
    update_data = {
        "title": "Updated Title",
        "description": "Updated Description"
    }
    
    update_response = requests.put(update_url, json=update_data, headers=headers)
    
    # The response should indicate that the item was not found
    # Typically this would be a 404 status code
    assert update_response.status_code == 404, f"Expected 404 status code, but got {update_response.status_code}: {update_response.text}"
    
    # Check that the response contains an error message indicating item not found
    response_data = update_response.json()
    
    # The response should have a 'detail' field with an error message
    assert "detail" in response_data, f"Response should contain 'detail' field: {response_data}"
    
    # The detail should indicate that the item was not found
    detail = response_data["detail"]
    assert isinstance(detail, str), f"Detail should be a string: {detail}"
    assert "not found" in detail.lower() or "not exist" in detail.lower(), \
        f"Detail should indicate item not found: {detail}"
