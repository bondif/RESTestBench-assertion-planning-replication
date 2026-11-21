import pytest
import requests


def test_password_update_rejects_short_new_password():
    """
    Test that password update rejects new_password shorter than 8 characters.
    Test with exactly 7 characters.
    """
    base_url = "http://localhost:8000"
    
    # First, we need to get an access token
    # We'll use the login endpoint to get a token
    login_url = f"{base_url}/api/v1/login/access-token"
    
    # Use test credentials - we need to register a user first or use existing ones
    # Let's register a new user for this test
    register_url = f"{base_url}/api/v1/users/signup"
    
    # Register a new user
    register_data = {
        "email": "test_short_pw@example.com",
        "password": "ValidPass123",
        "full_name": "Test User"
    }
    
    register_response = requests.post(register_url, json=register_data)
    
    # If user already exists, try to login instead
    if register_response.status_code == 400:
        # User might already exist, try to login
        login_data = {
            "username": "test_short_pw@example.com",
            "password": "ValidPass123"
        }
        login_response = requests.post(login_url, data=login_data)
        assert login_response.status_code == 200, f"Login failed: {login_response.text}"
        token = login_response.json()["access_token"]
    else:
        assert register_response.status_code == 200, f"Registration failed: {register_response.text}"
        # Now login to get token
        login_data = {
            "username": "test_short_pw@example.com",
            "password": "ValidPass123"
        }
        login_response = requests.post(login_url, data=login_data)
        assert login_response.status_code == 200, f"Login failed: {login_response.text}"
        token = login_response.json()["access_token"]
    
    # Now try to update password with a 7-character new_password
    update_password_url = f"{base_url}/api/v1/users/me/password"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # new_password is exactly 7 characters (shorter than 8)
    update_data = {
        "current_password": "ValidPass123",
        "new_password": "1234567"  # Exactly 7 characters
    }
    
    response = requests.patch(update_password_url, json=update_data, headers=headers)
    
    # The API should reject this with a 422 validation error
    assert response.status_code == 422, f"Expected 422 but got {response.status_code}: {response.text}"
    
    # Verify the response structure contains validation error details
    response_json = response.json()
    assert "detail" in response_json, "Response should contain 'detail' field"
    assert isinstance(response_json["detail"], list), "'detail' should be a list"
    assert len(response_json["detail"]) > 0, "Should have at least one validation error"
    
    # Check that the error is related to new_password
    error_details = response_json["detail"]
    found_new_password_error = False
    for error in error_details:
        if "loc" in error and "new_password" in error["loc"]:
            found_new_password_error = True
            break
    
    assert found_new_password_error, f"Expected validation error for new_password, got: {error_details}"
