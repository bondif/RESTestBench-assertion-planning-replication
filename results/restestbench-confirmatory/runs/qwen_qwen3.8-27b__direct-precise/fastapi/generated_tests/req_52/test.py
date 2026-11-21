import pytest
import requests


def test_update_password_with_short_current_password_returns_422():
    base_url = "http://localhost:8000"
    
    # Step 1: Register a new user
    signup_url = f"{base_url}/api/v1/users/signup"
    signup_payload = {
        "email": "test52@example.com",
        "password": "oldpass123"
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    
    # The user might already exist, so we accept 200 or 400 (or similar)
    # But for the test to proceed, we need to be able to login
    # If signup fails because user exists, that's fine, we can still login
    
    # Step 2: Login to get token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "test52@example.com",
        "password": "oldpass123"
    }
    login_response = requests.post(login_url, data=login_data)
    
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response missing access_token"
    access_token = token_data["access_token"]
    
    # Step 3: Attempt to update password with current_password of exactly 7 characters
    update_password_url = f"{base_url}/api/v1/users/me/password"
    update_payload = {
        "current_password": "1234567",  # Exactly 7 characters, should fail validation (minLength: 8)
        "new_password": "newpass123"
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    update_response = requests.patch(update_password_url, json=update_payload, headers=headers)
    
    # Verify the response status is 422 (validation error)
    assert update_response.status_code == 422, f"Expected 422 but got {update_response.status_code}: {update_response.text}"
    
    # Verify the response structure contains validation error details
    response_json = update_response.json()
    assert "detail" in response_json, "Response missing 'detail' field"
    assert isinstance(response_json["detail"], list), "'detail' should be a list"
    assert len(response_json["detail"]) > 0, "'detail' list should not be empty"
    
    # Verify the validation error is related to current_password
    error_details = response_json["detail"]
    current_password_error_found = False
    for error in error_details:
        assert "loc" in error, "Error missing 'loc' field"
        assert "msg" in error, "Error missing 'msg' field"
        assert "type" in error, "Error missing 'type' field"
        # Check if the error is for current_password
        if "current_password" in error["loc"]:
            current_password_error_found = True
            break
    
    assert current_password_error_found, f"No validation error found for current_password. Errors: {error_details}"
