import pytest
import requests
import uuid


def test_delete_non_existing_item_reports_item_not_found():
    """
    Test that deleting a non-existing item returns an appropriate error message
    indicating the item was not found.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Login to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Step 2: Generate a random UUID that is very unlikely to exist
    non_existing_item_id = str(uuid.uuid4())
    
    # Step 3: Attempt to delete the non-existing item
    delete_url = f"{base_url}/api/v1/items/{non_existing_item_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    delete_response = requests.delete(delete_url, headers=headers)
    
    # The API should return a 404 status code for non-existing items
    assert delete_response.status_code == 404, f"Expected 404 status code, but got {delete_response.status_code}: {delete_response.text}"
    
    # Check that the response contains a message indicating the item was not found
    response_data = delete_response.json()
    
    # The response should have a 'detail' field with a message about item not found
    assert "detail" in response_data, f"Response does not contain 'detail' field: {response_data}"
    
    detail = response_data["detail"]
    # The detail should be a string containing "not found" (case-insensitive)
    assert isinstance(detail, str), f"Expected 'detail' to be a string, but got {type(detail)}"
    assert "not found" in detail.lower(), f"Expected 'not found' in detail message, but got: {detail}"
