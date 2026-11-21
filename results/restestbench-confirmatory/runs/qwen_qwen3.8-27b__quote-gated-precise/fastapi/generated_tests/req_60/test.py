import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_login_and_invalid_uuid_item():
    # Step 1: Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test60@example.com",
        "password": "validpass123"
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    assert signup_response.status_code == 200, f"Expected 200 for signup, got {signup_response.status_code}"

    # Step 2: Login to get token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "test60@example.com",
        "password": "validpass123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Expected 200 for login, got {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 3: Attempt to GET /api/v1/items/not-a-uuid (invalid UUID format)
    item_url = f"{BASE_URL}/api/v1/items/not-a-uuid"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    item_response = requests.get(item_url, headers=headers)

    # Step 4: Verify the response status is 422 (validation error)
    assert item_response.status_code == 422, f"Expected 422 for invalid UUID, got {item_response.status_code}"
