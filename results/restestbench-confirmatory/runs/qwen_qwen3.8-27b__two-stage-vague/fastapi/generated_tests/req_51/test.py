import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_password_update_rejects_new_password_longer_than_128_chars():
    """
    Test that a PATCH request to /api/v1/users/me/password with a new_password
    of exactly 129 characters is rejected with a 422 status code.
    """
    # First, we need to get an access token to authenticate the request.
    # We'll use a dummy user for this test since we're only testing validation.
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    
    # Get access token
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    
    # If login fails, we can't proceed with the authenticated request
    if login_response.status_code != 200:
        pytest.fail(f"Failed to get access token: {login_response.status_code} - {login_response.text}")
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    
    if not access_token:
        pytest.fail("Access token not found in login response")
    
    # Prepare the password update request with a 129-character new_password
    long_password = "a" * 129  # Exactly 129 characters
    
    update_password_data = {
        "current_password": "admin12345",  # Valid current password (8-40 chars)
        "new_password": long_password  # 129 characters, should be rejected
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Make the PATCH request
    response = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json=update_password_data,
        headers=headers
    )
    
    # Assert that the response status code is 422
    assert response.status_code == 422, f"Expected 422 status code, but got {response.status_code}"
