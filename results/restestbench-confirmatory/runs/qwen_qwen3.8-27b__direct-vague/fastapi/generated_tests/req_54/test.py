import pytest
import requests


def test_item_creation_rejects_title_longer_than_255_characters():
    """
    Test that item creation rejects a title longer than 255 characters.
    We test with exactly 256 characters.
    """
    base_url = "http://localhost:8000"
    
    # First, we need to get an access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # If login fails with 401 or 400, try with different credentials
    if login_response.status_code not in [200, 201]:
        # Try with alternative credentials
        login_data = {
            "username": "test@example.com",
            "password": "test12345"
        }
        login_response = requests.post(login_url, data=login_data)
    
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Now try to create an item with a title that is 256 characters long
    create_item_url = f"{base_url}/api/v1/items/"
    
    # Create a title that is exactly 256 characters
    long_title = "a" * 256
    
    item_data = {
        "title": long_title,
        "description": "This is a test item with a long title"
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(create_item_url, json=item_data, headers=headers)
    
    # The API should reject this with a 422 validation error
    assert response.status_code == 422, f"Expected 422 status code, but got {response.status_code}: {response.text}"
    
    # Verify the response contains validation error details
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field"
    
    # The detail should be a list of validation errors
    assert isinstance(response_data["detail"], list), "Detail should be a list"
    assert len(response_data["detail"]) > 0, "Detail list should not be empty"
    
    # Check that at least one error is related to the title field
    title_errors = [
        error for error in response_data["detail"] 
        if "title" in error.get("loc", [])
    ]
    assert len(title_errors) > 0, "Should have validation error for title field"
    
    # Verify the error message mentions the length constraint
    title_error = title_errors[0]
    assert "string" in title_error.get("type", "").lower() or "length" in title_error.get("msg", "").lower(), \
        f"Error should relate to string length constraint, got: {title_error}"
