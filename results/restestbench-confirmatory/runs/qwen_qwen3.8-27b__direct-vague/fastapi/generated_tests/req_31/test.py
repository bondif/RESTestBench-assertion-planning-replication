import pytest
import requests


def test_password_change_rejected_when_current_and_new_are_same_incorrect_string():
    """
    Test that attempting to change the current user's password by submitting
    the same incorrect string for both current and new password is rejected.
    
    Admin credentials: admin@example.com / password123
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Login to get access token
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
    
    # Step 2: Attempt to change password with same incorrect string for current and new password
    # The current password is "password123", so we use a different incorrect string
    # for both current_password and new_password to test the rejection
    update_password_url = f"{base_url}/api/v1/users/me/password"
    
    # Use the same incorrect string for both current and new password
    incorrect_password = "wrongpassword123"
    
    update_password_data = {
        "current_password": incorrect_password,
        "new_password": incorrect_password
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    update_response = requests.patch(
        update_password_url,
        json=update_password_data,
        headers=headers
    )
    
    # The request should be rejected because the current password is incorrect
    # Expected status codes for rejection: 400 (Bad Request) or 401 (Unauthorized) or 403 (Forbidden)
    assert update_response.status_code in [400, 401, 403], (
        f"Expected rejection with status 400, 401, or 403, but got {update_response.status_code}: {update_response.text}"
    )
    
    # Verify the response contains an error message
    if update_response.status_code == 400:
        response_json = update_response.json()
        assert "detail" in response_json or "message" in response_json, (
            f"Expected error detail in response, got: {response_json}"
        )
    
    # Verify that the password was NOT changed by attempting to login with the new password
    # If the password was incorrectly changed, login with the new password would succeed
    login_with_new_password_data = {
        "username": "admin@example.com",
        "password": incorrect_password
    }
    
    login_new_response = requests.post(login_url, data=login_with_new_password_data)
    
    # The login with the incorrect password should fail, confirming the password wasn't changed
    assert login_new_response.status_code in [400, 401, 403], (
        f"Password was incorrectly changed! Login with new password succeeded with status {login_new_response.status_code}"
    )
    
    # Verify that the original password still works
    login_original_response = requests.post(login_url, data=login_data)
    assert login_original_response.status_code == 200, (
        f"Original password no longer works! Status: {login_original_response.status_code}"
    )
