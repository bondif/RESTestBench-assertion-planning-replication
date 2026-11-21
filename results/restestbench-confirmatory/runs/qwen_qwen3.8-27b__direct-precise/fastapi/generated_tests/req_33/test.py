import pytest
import requests


def test_update_own_password_same_as_current():
    """
    Test that updating own password with the same current and new password
    returns a 400 status with the appropriate error message.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Authenticate as superuser to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Step 2: Update own password with same current and new password
    update_password_url = f"{base_url}/api/v1/users/me/password"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # The configured first superuser password is "password123"
    password_payload = {
        "current_password": "password123",
        "new_password": "password123"
    }
    
    update_response = requests.patch(update_password_url, headers=headers, json=password_payload)
    
    # Step 3: Verify response status is 400
    assert update_response.status_code == 400, f"Expected status 400, got {update_response.status_code}: {update_response.text}"
    
    # Step 4: Verify response JSON body contains 'detail' field with expected message
    response_json = update_response.json()
    assert "detail" in response_json, f"'detail' field not found in response: {response_json}"
    assert response_json["detail"] == "New password cannot be the same as the current one", \
        f"Expected detail 'New password cannot be the same as the current one', got: {response_json['detail']}"
