import pytest
import requests


def test_reset_password_with_invalid_token():
    """
    Test that resetting a password with an invalid token returns HTTP 400
    with a 'detail' field containing exactly 'Invalid token'.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    login_json = login_response.json()
    assert "access_token" in login_json, "Login response does not contain 'access_token'"
    
    access_token = login_json["access_token"]
    
    # Step 2: Attempt to reset password with an invalid token
    reset_password_url = f"{base_url}/api/v1/reset-password/"
    reset_password_data = {
        "new_password": "changethis",
        "token": "invalid"
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    reset_response = requests.post(reset_password_url, json=reset_password_data, headers=headers)
    
    # Step 3: Verify the response
    # Check HTTP status code is 400
    assert reset_response.status_code == 400, f"Expected status 400, got {reset_response.status_code}: {reset_response.text}"
    
    # Check JSON body contains a 'detail' field
    response_json = reset_response.json()
    assert "detail" in response_json, f"Response does not contain 'detail' field: {response_json}"
    
    # Check the value of 'detail' is exactly 'Invalid token'
    assert response_json["detail"] == "Invalid token", f"Expected detail to be 'Invalid token', got '{response_json['detail']}'"
