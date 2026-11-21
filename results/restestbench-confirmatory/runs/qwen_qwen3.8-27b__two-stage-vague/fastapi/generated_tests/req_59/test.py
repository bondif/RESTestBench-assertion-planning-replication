import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_get_user_by_invalid_uuid_returns_422():
    # Step 1: Login to get access token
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

    # Step 2: Attempt to get user with invalid UUID
    user_id = "not-a-uuid"
    get_user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    response = requests.get(get_user_url, headers=headers)
    
    # Assertion 1: Should return 422 status code
    assert response.status_code == 422, f"Expected 422 status code, but got {response.status_code}"
    
    # Assertion 2: Response body should contain a 'detail' field
    response_body = response.json()
    assert "detail" in response_body, "Response body does not contain 'detail' field"
