import pytest
import requests


def test_signup_login_and_update_profile_with_invalid_email():
    base_url = "http://localhost:8000"
    
    # Step 1: Register a new user
    signup_url = f"{base_url}/api/v1/users/signup"
    signup_payload = {
        "email": "test58@example.com",
        "password": "validpass123",
        "full_name": "Test User 58"
    }
    
    signup_response = requests.post(signup_url, json=signup_payload)
    
    # The signup might return 200 if successful, or 400/409 if user already exists
    # We'll proceed with login regardless, as the user should exist after this step
    # If signup fails with 400 due to existing user, that's acceptable for our test flow
    
    # Step 2: Login to get token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "test58@example.com",
        "password": "validpass123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    login_data_response = login_response.json()
    assert "access_token" in login_data_response, "Login response missing access_token"
    
    access_token = login_data_response["access_token"]
    assert isinstance(access_token, str) and len(access_token) > 0, "Access token should be a non-empty string"
    
    # Step 3: Attempt to update profile with invalid email
    update_url = f"{base_url}/api/v1/users/me"
    update_payload = {
        "email": "invalid@"
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    update_response = requests.patch(update_url, json=update_payload, headers=headers)
    
    # Verify the response status is 422 (validation error)
    assert update_response.status_code == 422, f"Expected status 422, got {update_response.status_code}: {update_response.text}"
    
    # Verify the response structure matches HTTPValidationError schema
    response_data = update_response.json()
    assert "detail" in response_data, "Response missing 'detail' field"
    assert isinstance(response_data["detail"], list), "'detail' should be a list"
    assert len(response_data["detail"]) > 0, "'detail' list should not be empty"
    
    # Verify the validation error details
    for error in response_data["detail"]:
        assert "loc" in error, "Error object missing 'loc' field"
        assert "msg" in error, "Error object missing 'msg' field"
        assert "type" in error, "Error object missing 'type' field"
        assert isinstance(error["loc"], list), "'loc' should be a list"
        assert isinstance(error["msg"], str), "'msg' should be a string"
        assert isinstance(error["type"], str), "'type' should be a string"
    
    # Verify that the error is related to the email field
    email_errors = [e for e in response_data["detail"] if "email" in e["loc"]]
    assert len(email_errors) > 0, "Expected validation error for 'email' field"
