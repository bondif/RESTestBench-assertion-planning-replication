import pytest
import requests


def test_password_update_rejects_new_password_longer_than_128_chars():
    """
    Test that password update should reject new_password longer than 128 characters.
    Test with exactly 129 characters.
    """
    base_url = "http://localhost:8000"
    
    # First, we need to get an access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # If login fails with 401 or 400, we might need to register first
    if login_response.status_code not in [200, 201]:
        # Try to register a user first
        register_url = f"{base_url}/api/v1/users/signup"
        register_data = {
            "email": "admin@example.com",
            "password": "admin12345",
            "full_name": "Admin User"
        }
        register_response = requests.post(register_url, json=register_data)
        
        # If registration succeeds, try login again
        if register_response.status_code in [200, 201]:
            login_response = requests.post(login_url, data=login_data)
    
    # If we still can't get a token, we can't proceed with authenticated request
    if login_response.status_code not in [200, 201]:
        # As a fallback, we'll test the validation without authentication
        # The API should still validate the input before checking auth
        pass
    
    # Get the access token
    if login_response.status_code in [200, 201]:
        token_data = login_response.json()
        access_token = token_data.get("access_token")
        headers = {"Authorization": f"Bearer {access_token}"}
    else:
        # If we can't authenticate, we'll still make the request to test validation
        headers = {}
    
    # Create a new_password that is exactly 129 characters long
    new_password = "a" * 129
    
    # The current_password should be valid (8-40 chars)
    current_password = "admin12345"
    
    # Make the password update request
    update_password_url = f"{base_url}/api/v1/users/me/password"
    payload = {
        "current_password": current_password,
        "new_password": new_password
    }
    
    response = requests.patch(update_password_url, json=payload, headers=headers)
    
    # The API should reject this with a 422 validation error
    # because new_password exceeds the maximum length
    assert response.status_code == 422, f"Expected 422 status code, got {response.status_code}"
    
    # Verify the response contains validation error details
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field"
    
    # The detail should be a list of validation errors
    detail = response_data["detail"]
    assert isinstance(detail, list), "Detail should be a list"
    assert len(detail) > 0, "Detail should contain at least one validation error"
    
    # Check that at least one error is related to new_password
    new_password_errors = [
        error for error in detail 
        if any("new_password" in str(loc) for loc in error.get("loc", []))
    ]
    
    assert len(new_password_errors) > 0, "Should have validation error for new_password"
    
    # Verify the error message mentions the length constraint
    error_msg = new_password_errors[0].get("msg", "")
    assert "length" in error_msg.lower() or "max" in error_msg.lower() or "too long" in error_msg.lower(), \
        f"Error message should mention length constraint, got: {error_msg}"
