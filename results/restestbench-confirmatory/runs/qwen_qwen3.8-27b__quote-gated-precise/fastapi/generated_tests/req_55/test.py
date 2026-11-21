import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_signup_login_and_create_item_with_256_char_description():
    # Step 1: Register a new user
    signup_payload = {
        "email": "test55@example.com",
        "password": "validpass123"
    }
    signup_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload
    )
    # Assert that registration was successful (status 200)
    assert signup_response.status_code == 200, f"Signup failed with status {signup_response.status_code}: {signup_response.text}"

    # Step 2: Login to get token
    login_data = {
        "username": "test55@example.com",
        "password": "validpass123"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    # Assert that login was successful (status 200)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 3: Attempt to create item with 256-character description
    item_payload = {
        "title": "Valid Title",
        "description": "a" * 256
    }
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    create_item_response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers=headers
    )
    
    # Step 4: Verify the response status is 422
    assert create_item_response.status_code == 422, f"Expected status 422, but got {create_item_response.status_code}: {create_item_response.text}"
