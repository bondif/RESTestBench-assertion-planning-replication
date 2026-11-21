import pytest
import requests
import uuid


def test_change_password_with_wrong_current_password():
    """
    Test that changing password with an incorrect current password returns 400
    with detail message 'Incorrect password'.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Sign in using the built-in admin account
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
    
    # Step 2: Generate a random string that does not match the real password
    # The random string must be at least 8 characters and at most 40 characters
    random_password = f"random_{uuid.uuid4().hex[:16]}"
    
    # Step 3: Attempt to change the password with wrong current password
    change_password_url = f"{base_url}/api/v1/users/me/password"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "current_password": random_password,
        "new_password": random_password
    }
    
    change_password_response = requests.patch(change_password_url, headers=headers, json=payload)
    
    # Step 4: Verify the response status is 400
    assert change_password_response.status_code == 400, f"Expected status 400, got {change_password_response.status_code}: {change_password_response.text}"
    
    # Step 5: Verify the response body contains a detail message equal to 'Incorrect password'
    response_body = change_password_response.json()
    assert "detail" in response_body, f"Response body does not contain 'detail' field: {response_body}"
    assert response_body["detail"] == "Incorrect password", f"Expected detail 'Incorrect password', got '{response_body['detail']}'"
