import pytest
import requests


def test_password_update_with_short_new_password_returns_422():
    """
    Test that updating password with a new_password of exactly 7 characters
    (less than the minimum required 8) returns a 422 validation error.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Register a new user
    signup_url = f"{base_url}/api/v1/users/signup"
    signup_payload = {
        "email": "test50@example.com",
        "password": "oldpass123",
        "full_name": "Test User 50"
    }
    
    signup_response = requests.post(signup_url, json=signup_payload)
    
    # The signup might return 200 if successful, or 400/409 if user already exists
    # We'll proceed with login regardless, as the user should exist
    # If signup fails with 400 due to existing user, that's fine for our test
    
    # Step 2: Login to get token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "test50@example.com",
        "password": "oldpass123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    login_data_response = login_response.json()
    assert "access_token" in login_data_response, "Login response missing access_token"
    
    access_token = login_data_response["access_token"]
    assert isinstance(access_token, str) and len(access_token) > 0, "Access token should be a non-empty string"
    
    # Step 3: Attempt to update password with a new_password of exactly 7 characters
    update_password_url = f"{base_url}/api/v1/users/me/password"
    update_password_payload = {
        "current_password": "oldpass123",
        "new_password": "1234567"  # Exactly 7 characters, less than minimum 8
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    update_response = requests.patch(update_password_url, json=update_password_payload, headers=headers)
    
    # Verify the response status is 422 (validation error)
    assert update_response.status_code == 422, f"Expected status 422 but got {update_response.status_code}: {update_response.text}"
    
    # Verify the response body contains validation error details
    response_data = update_response.json()
    assert "detail" in response_data, "Response should contain 'detail' field for validation errors"
    
    # The detail should be a list of validation errors
    assert isinstance(response_data["detail"], list), "Detail should be a list of validation errors"
    assert len(response_data["detail"]) > 0, "Detail list should not be empty"
    
    # Check that at least one validation error is related to new_password
    new_password_errors = [
        error for error in response_data["detail"]
        if "new_password" in error.get("loc", [])
    ]
    
    assert len(new_password_errors) > 0, "Should have validation error for new_password"
    
    # Verify the error message indicates a minimum length issue
    for error in new_password_errors:
        assert "min_length" in error.get("type", "") or "too short" in error.get("msg", "").lower() or "at least" in error.get("msg", "").lower(), \
            f"Error should indicate minimum length violation, got: {error}"
