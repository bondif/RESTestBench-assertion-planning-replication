import pytest
import requests
import uuid


def test_register_login_and_get_profile():
    base_url = "http://localhost:8000"
    
    # Generate unique test email and password
    test_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    test_password = "TestPass123!"
    test_full_name = "Test User"
    
    # Step 1: Register a new user
    register_url = f"{base_url}/api/v1/users/signup"
    register_payload = {
        "email": test_email,
        "password": test_password,
        "full_name": test_full_name
    }
    
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    # Step 2: Login to obtain access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": test_email,
        "password": test_password
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    login_data_response = login_response.json()
    assert "access_token" in login_data_response, "Access token not found in login response"
    access_token = login_data_response["access_token"]
    
    # Step 3: Retrieve authenticated user's profile
    me_url = f"{base_url}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    me_response = requests.get(me_url, headers=headers)
    assert me_response.status_code == 200, f"Get profile failed with status {me_response.status_code}: {me_response.text}"
    
    # Verify response body is present (non-empty)
    assert me_response.text is not None and len(me_response.text) > 0, "Response body is empty"
    
    # Parse JSON response
    profile_data = me_response.json()
    
    # Verify response JSON field "is_active" is True
    assert "is_active" in profile_data, "is_active field not found in profile response"
    assert profile_data["is_active"] is True, f"Expected is_active to be True, got {profile_data['is_active']}"
    
    # Verify response JSON field "is_superuser" is False
    assert "is_superuser" in profile_data, "is_superuser field not found in profile response"
    assert profile_data["is_superuser"] is False, f"Expected is_superuser to be False, got {profile_data['is_superuser']}"
    
    # Verify response JSON field "email" equals the email used when registering the user
    assert "email" in profile_data, "email field not found in profile response"
    assert profile_data["email"] == test_email, f"Expected email to be {test_email}, got {profile_data['email']}"
