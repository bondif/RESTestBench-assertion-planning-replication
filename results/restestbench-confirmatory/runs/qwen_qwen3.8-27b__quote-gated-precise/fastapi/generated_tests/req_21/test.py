import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_register_login_and_read_current_user():
    # Generate a unique email address for the test user
    unique_id = uuid.uuid4().hex
    email = f"test_{unique_id}@example.com"
    password = "testpass123"

    # Step 1: Register a new user
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200, f"Registration failed: {register_response.text}"

    # Step 2: Obtain an access token via login
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 3: Retrieve the authenticated user's profile
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    me_response = requests.get(me_url, headers=headers)
    assert me_response.status_code == 200, f"Failed to retrieve current user: {me_response.text}"

    # Assertions based on planned_assertions
    # 1. Verify the response body is present (non-empty)
    assert len(me_response.text) > 0, "Response body is empty"
    
    # Parse JSON
    user_data = me_response.json()
    
    # 2. Verify the response JSON field "is_active" is True
    assert user_data.get("is_active") is True, f"Expected is_active to be True, got {user_data.get('is_active')}"
    
    # 3. Verify the response JSON field "is_superuser" is False
    assert user_data.get("is_superuser") is False, f"Expected is_superuser to be False, got {user_data.get('is_superuser')}"
    
    # 4. Verify the response JSON field "email" equals the email used when registering the user
    assert user_data.get("email") == email, f"Expected email to be {email}, got {user_data.get('email')}"
