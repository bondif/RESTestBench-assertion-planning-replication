import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_item_creation_rejects_description_with_exact_256_characters():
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
    
    # Create an item with a description of exactly 256 characters
    description_256 = "a" * 256
    item_data = {
        "title": "Test Item",
        "description": description_256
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
    
    # The requirement states that item creation should reject description with exact 256 characters
    # This should result in a 422 validation error
    assert create_response.status_code == 422, f"Expected 422 for 256-char description, got {create_response.status_code}: {create_response.text}"
