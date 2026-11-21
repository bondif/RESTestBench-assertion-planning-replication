import pytest
import requests


def test_update_password_with_too_long_new_password():
    base_url = "http://localhost:8000"
    
    # Step 1: Register a new user
    signup_url = f"{base_url}/api/v1/users/signup"
    signup_payload = {
        "email": "test51@example.com",
        "password": "oldpass123"
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    
    # The user might already exist, so we accept 200 or 400 (if already registered)
    # But for the test to proceed, we need to be able to login
    # If signup fails because user exists, that's okay, we can still login
    
    # Step 2: Login to get token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "test51@example.com",
        "password": "oldpass123"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response missing access_token"
    access_token = token_data["access_token"]
    
    # Step 3: Attempt to update password with new_password of exactly 129 characters
    update_password_url = f"{base_url}/api/v1/users/me/password"
    new_password = "a" * 129  # 129 'a' characters
    update_payload = {
        "current_password": "oldpass123",
        "new_password": new_password
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    update_response = requests.patch(update_password_url, json=update_payload, headers=headers)
    
    # Verify the response status is 422 (validation error)
    assert update_response.status_code == 422, f"Expected status 422, got {update_response.status_code}: {update_response.text}"
    
    # Verify the response structure contains validation error details
    response_json = update_response.json()
    assert "detail" in response_json, "Response missing 'detail' field"
    assert isinstance(response_json["detail"], list), "'detail' should be a list"
    assert len(response_json["detail"]) > 0, "'detail' list should not be empty"
    
    # Verify the validation error is related to new_password
    found_new_password_error = False
    for error in response_json["detail"]:
        assert "loc" in error, "Error object missing 'loc' field"
        assert "msg" in error, "Error object missing 'msg' field"
        assert "type" in error, "Error object missing 'type' field"
        
        # Check if the error is for new_password field
        if "new_password" in error["loc"]:
            found_new_password_error = True
            # The error should indicate a length constraint violation
            assert "string" in error["type"].lower() or "length" in error["msg"].lower() or "too long" in error["msg"].lower(), \
                f"Expected length-related error for new_password, got: {error}"
    
    assert found_new_password_error, "No validation error found for new_password field"
