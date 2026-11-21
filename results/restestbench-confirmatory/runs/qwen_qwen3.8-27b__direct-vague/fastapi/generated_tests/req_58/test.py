import pytest
import requests


def test_user_profile_update_rejects_invalid_email_format():
    """
    Test that user profile update rejects invalid email format.
    Uses 'invalid@' as the invalid email string.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Login to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # If login fails with 401, try with different credentials or skip
    # But we need to proceed, so let's assume standard test credentials
    if login_response.status_code != 200:
        # Try alternative common test credentials
        login_data_alt = {
            "username": "test@example.com",
            "password": "test12345"
        }
        login_response = requests.post(login_url, data=login_data_alt)
    
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Step 2: Get current user info to know the user ID
    me_url = f"{base_url}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    me_response = requests.get(me_url, headers=headers)
    assert me_response.status_code == 200, f"Failed to get current user: {me_response.text}"
    
    user_data = me_response.json()
    user_id = user_data["id"]
    
    # Step 3: Attempt to update user profile with invalid email 'invalid@'
    update_url = f"{base_url}/api/v1/users/{user_id}"
    update_payload = {
        "email": "invalid@"
    }
    
    update_response = requests.patch(update_url, headers=headers, json=update_payload)
    
    # The API should reject the invalid email format with a 422 validation error
    assert update_response.status_code == 422, f"Expected 422 for invalid email, got {update_response.status_code}: {update_response.text}"
    
    # Verify the response contains validation error details
    response_data = update_response.json()
    assert "detail" in response_data, "Response should contain 'detail' field for validation errors"
    
    # Verify the error is related to email validation
    detail = response_data["detail"]
    assert isinstance(detail, list), "Detail should be a list of validation errors"
    assert len(detail) > 0, "Should have at least one validation error"
    
    # Check that at least one error is related to the email field
    email_errors = [err for err in detail if "email" in err.get("loc", [])]
    assert len(email_errors) > 0, "Should have validation error for email field"
