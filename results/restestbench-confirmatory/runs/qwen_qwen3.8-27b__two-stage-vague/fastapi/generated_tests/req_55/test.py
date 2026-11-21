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
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Create a description with exactly 256 characters
    description = "a" * 256
    assert len(description) == 256, "Description length should be exactly 256 characters"
    
    # Create item with the 256-character description
    item_data = {
        "title": "Test Item",
        "description": description
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_data,
        headers=headers
    )
    
    # Assert that the request is rejected with 422 status code
    assert response.status_code == 422, f"Expected 422 status code, but got {response.status_code}"
