import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_item_creation_rejects_empty_title():
    # First, get an access token
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Now try to create an item with an empty title
    item_data = {
        "title": "",
        "description": "Test item with empty title"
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
    
    # The requirement states that item creation should reject empty title (0 characters)
    # This should result in a 422 validation error
    assert create_response.status_code == 422, f"Expected 422 for empty title, got {create_response.status_code}: {create_response.text}"
