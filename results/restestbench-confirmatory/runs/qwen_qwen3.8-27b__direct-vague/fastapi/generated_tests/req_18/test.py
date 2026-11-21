import pytest
import requests


def test_reset_password_with_invalid_token_is_rejected():
    """
    Test that resetting a password with an invalid reset token is rejected.
    
    The API should return a 400 Bad Request (or similar error status) when
    an invalid token is provided, and the password should NOT be changed.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Register a new user to have a known account
    register_url = f"{base_url}/api/v1/users/signup"
    register_payload = {
        "email": "invalid_token_test@example.com",
        "password": "TestPassword123!",
        "full_name": "Invalid Token Test User"
    }
    
    register_response = requests.post(register_url, json=register_payload)
    
    # If user already exists, that's fine - we just need a valid user
    # The key test is about the reset token being invalid
    assert register_response.status_code in [200, 400, 409], f"Unexpected registration status: {register_response.status_code}"
    
    # Step 2: Attempt to reset password with an INVALID token
    reset_url = f"{base_url}/api/v1/reset-password/"
    invalid_token = "this-is-an-invalid-reset-token-12345"
    new_password = "NewPassword456!"
    
    reset_payload = {
        "token": invalid_token,
        "new_password": new_password
    }
    
    reset_response = requests.post(reset_url, json=reset_payload)
    
    # The API should reject the reset with an invalid token
    # Expected: 400 Bad Request or 404 Not Found or similar error
    # It should NOT be 200 (success)
    assert reset_response.status_code != 200, \
        f"Password reset with invalid token should be rejected, but got status 200. Response: {reset_response.text}"
    
    # Common rejection status codes: 400, 404, 422
    assert reset_response.status_code in [400, 404, 422], \
        f"Expected rejection status code (400, 404, or 422), but got {reset_response.status_code}. Response: {reset_response.text}"
    
    # Verify the response has a meaningful error message
    if reset_response.status_code == 422:
        # Validation error format
        data = reset_response.json()
        assert "detail" in data, f"Expected 'detail' in 422 response, got: {data}"
    else:
        # For 400 or 404, check that there's some error indication
        data = reset_response.json()
        # The response should contain some error information
        assert data is not None, "Response body should not be empty for error responses"
    
    # Step 3: Verify that the original password still works (password was NOT changed)
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "invalid_token_test@example.com",
        "password": "TestPassword123!"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # The original password should still be valid since the reset was rejected
    assert login_response.status_code == 200, \
        f"Original password should still work after failed reset. Got status {login_response.status_code}. Response: {login_response.text}"
    
    # Verify the response contains an access token
    token_data = login_response.json()
    assert "access_token" in token_data, f"Expected 'access_token' in login response, got: {token_data}"
    assert token_data["access_token"], "Access token should not be empty"
    
    # Step 4: Verify that the new password does NOT work (confirming password wasn't changed)
    login_data_new = {
        "username": "invalid_token_test@example.com",
        "password": new_password
    }
    
    login_response_new = requests.post(login_url, data=login_data_new)
    
    # The new password should NOT work since the reset was rejected
    assert login_response_new.status_code != 200, \
        f"New password should NOT work after failed reset. Got status {login_response_new.status_code}."
