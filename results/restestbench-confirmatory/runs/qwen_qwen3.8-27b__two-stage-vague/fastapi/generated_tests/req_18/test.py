import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_reset_password_with_invalid_token_is_rejected():
    """
    Test that resetting a password with an invalid reset token is rejected
    and the user's password is not changed.
    """
    # Step 1: Create a new user to have a known password
    email = "test_invalid_reset@example.com"
    password = "InitialPass123"
    
    create_user_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    
    create_user_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=create_user_payload
    )
    
    # Structural precondition: User creation should succeed for the test to proceed
    assert create_user_response.status_code == 200, f"Failed to create user: {create_user_response.text}"
    
    # Step 2: Attempt to reset password with an invalid token
    invalid_token = "invalid-reset-token-12345"
    new_password = "NewPass12345"
    
    reset_payload = {
        "token": invalid_token,
        "new_password": new_password
    }
    
    reset_response = requests.post(
        f"{BASE_URL}/api/v1/reset-password/",
        json=reset_payload
    )
    
    # Assertion 1: The reset request with invalid token should be rejected with non-2xx status
    assert reset_response.status_code >= 400, (
        f"Expected non-2xx status code for invalid reset token, "
        f"but got {reset_response.status_code}: {reset_response.text}"
    )
    
    # Step 3: Verify that the user's password has NOT been changed
    # Try to login with the original password - should succeed
    login_payload = {
        "username": email,
        "password": password
    }
    
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload
    )
    
    # Assertion 2: The user's password is not changed, so login with original password should succeed
    assert login_response.status_code == 200, (
        f"Expected login with original password to succeed (password should not be changed), "
        f"but got {login_response.status_code}: {login_response.text}"
    )
    
    # Additionally, verify that login with the new password fails (password was not changed)
    login_payload_new = {
        "username": email,
        "password": new_password
    }
    
    login_response_new = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload_new
    )
    
    # Login with new password should fail since password wasn't changed
    assert login_response_new.status_code != 200, (
        f"Expected login with new password to fail (password should not be changed), "
        f"but got {login_response_new.status_code}: {login_response_new.text}"
    )
