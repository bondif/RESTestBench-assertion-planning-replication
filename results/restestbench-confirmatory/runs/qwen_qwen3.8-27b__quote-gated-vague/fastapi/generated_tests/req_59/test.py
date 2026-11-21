import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_get_user_by_id_rejects_invalid_uuid():
    # Step 1: Authenticate as admin to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 2: Attempt to get user by ID with an invalid UUID format
    invalid_user_id = "not-a-uuid"
    user_url = f"{BASE_URL}/api/v1/users/{invalid_user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    response = requests.get(user_url, headers=headers)
    
    # The API should reject the invalid UUID format, typically with a 422 Validation Error
    assert response.status_code == 422, f"Expected 422 for invalid UUID, but got {response.status_code}"
