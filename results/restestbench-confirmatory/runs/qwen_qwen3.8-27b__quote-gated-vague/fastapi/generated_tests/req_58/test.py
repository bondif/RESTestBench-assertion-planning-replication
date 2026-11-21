import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_user_profile_update_rejects_invalid_email_format():
    """
    Test that user profile update rejects invalid email format 'invalid@'.
    """
    # First, we need to authenticate to get a token
    login_data = {
        "username": "admin@example.com",
        "password": "admin123"
    }
    
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    
    # Structural precondition: we need a valid token to proceed
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Now attempt to update user profile with invalid email
    update_data = {
        "email": "invalid@"
    }
    
    update_response = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        headers=headers,
        json=update_data
    )
    
    # The user profile update operation should reject invalid email format
    assert update_response.status_code == 422, f"Expected 422 for invalid email, got {update_response.status_code}"
    
    # Verify the response contains validation error details
    response_data = update_response.json()
    assert "detail" in response_data, "Response should contain 'detail' field for validation errors"
    assert isinstance(response_data["detail"], list), "'detail' should be a list of validation errors"
    assert len(response_data["detail"]) > 0, "Should have at least one validation error"
    
    # Check that the error is related to email field
    email_errors = [
        error for error in response_data["detail"] 
        if "email" in error.get("loc", [])
    ]
    assert len(email_errors) > 0, "Should have validation error for email field"
