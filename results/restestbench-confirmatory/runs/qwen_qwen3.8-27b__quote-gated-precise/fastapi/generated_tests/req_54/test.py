import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_item_creation_with_invalid_title_length():
    # Step 1: Register a new user
    signup_payload = {
        "email": "test54@example.com",
        "password": "validpass123"
    }
    signup_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload
    )
    assert signup_response.status_code == 200, f"Registration failed with status {signup_response.status_code}: {signup_response.text}"

    # Step 2: Login to get token
    login_data = {
        "username": "test54@example.com",
        "password": "validpass123"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 3: Attempt to create item with invalid title length (256 characters)
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    item_payload = {
        "title": "a" * 256,
        "description": "Test description"
    }
    item_response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers=headers
    )

    # Step 4: Verify the response status is 422
    assert item_response.status_code == 422, f"Expected status 422, but got {item_response.status_code}: {item_response.text}"
