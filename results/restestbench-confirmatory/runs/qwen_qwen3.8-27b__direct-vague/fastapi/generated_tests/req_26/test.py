import pytest
import requests


def test_duplicate_user_creation_rejected():
    """
    Test that duplicate creation of a user as admin is rejected.
    
    Scenario:
    1. Login as admin (admin@example.com / password123)
    2. Attempt to create a user with an email that already exists (admin@example.com)
    3. Verify that the request is rejected (non-200 status code)
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Login as admin to get access token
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
    
    # Step 2: Attempt to create a duplicate user (same email as admin)
    create_user_url = f"{base_url}/api/v1/users/"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Try to create a user with the same email as the admin
    duplicate_user_data = {
        "email": "admin@example.com",
        "password": "password123",
        "full_name": "Admin Duplicate"
    }
    
    create_response = requests.post(create_user_url, json=duplicate_user_data, headers=headers)
    
    # Step 3: Verify that the duplicate creation is rejected
    # The API should reject this with a 400 or 409 status code (or similar error)
    assert create_response.status_code != 200, "Duplicate user creation should be rejected but returned 200"
    assert create_response.status_code in [400, 409, 422], f"Expected error status code (400, 409, or 422) but got {create_response.status_code}"
    
    # Verify the response contains an error message
    response_json = create_response.json()
    assert "detail" in response_json, "Error response should contain a 'detail' field"
    
    # The detail should indicate that the email already exists or similar
    detail = response_json["detail"]
    if isinstance(detail, str):
        assert "already" in detail.lower() or "exist" in detail.lower() or "duplicate" in detail.lower(), \
            f"Error message should indicate duplicate email, got: {detail}"
    elif isinstance(detail, list):
        # For validation errors, check that there's an error related to email
        error_messages = [str(err) for err in detail]
        combined_errors = " ".join(error_messages).lower()
        assert "email" in combined_errors or "exist" in combined_errors or "duplicate" in combined_errors, \
            f"Error messages should relate to duplicate email, got: {combined_errors}"
