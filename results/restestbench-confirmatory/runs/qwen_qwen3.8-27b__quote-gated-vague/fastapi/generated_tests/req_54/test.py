import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_item_creation_rejects_title_longer_than_255_chars():
    # First, get an access token
    login_data = {
        "username": "admin@example.com",
        "password": "admin123"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Create a title with exactly 256 characters
    long_title = "a" * 256
    
    # Try to create an item with the long title
    item_data = {
        "title": long_title,
        "description": "Test item with long title"
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    create_response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_data,
        headers=headers
    )
    
    # The API should reject the item creation with a 422 validation error
    assert create_response.status_code == 422, f"Expected 422 but got {create_response.status_code}: {create_response.text}"
    
    # Verify the response contains validation error details
    response_data = create_response.json()
    assert "detail" in response_data, "Response should contain 'detail' field"
    assert isinstance(response_data["detail"], list), "'detail' should be a list"
    assert len(response_data["detail"]) > 0, "Should have at least one validation error"
    
    # Check that the error is related to the title field
    title_errors = [
        error for error in response_data["detail"] 
        if "title" in error.get("loc", [])
    ]
    assert len(title_errors) > 0, "Should have validation error for title field"
