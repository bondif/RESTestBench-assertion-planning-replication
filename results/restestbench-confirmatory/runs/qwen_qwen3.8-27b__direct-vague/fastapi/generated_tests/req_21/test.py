import pytest
import requests
import uuid
import time


def test_read_me_endpoint():
    """
    Test the read me endpoint. Confirm the returned profile matches the registered email,
    is active, and is not a superuser.
    """
    base_url = "http://localhost:8000"
    
    # Generate unique test data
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
    
    registered_user = register_response.json()
    assert "id" in registered_user, "Registered user response missing 'id'"
    assert registered_user["email"] == test_email, f"Registered email mismatch: {registered_user['email']} != {test_email}"
    
    # Step 2: Login to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": test_email,
        "password": test_password
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response missing 'access_token'"
    access_token = token_data["access_token"]
    
    # Step 3: Call the read me endpoint with the access token
    me_url = f"{base_url}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    me_response = requests.get(me_url, headers=headers)
    assert me_response.status_code == 200, f"Read me endpoint failed with status {me_response.status_code}: {me_response.text}"
    
    me_data = me_response.json()
    
    # Verify the returned profile matches the registered email
    assert "email" in me_data, "Response missing 'email' field"
    assert me_data["email"] == test_email, f"Email mismatch: expected {test_email}, got {me_data['email']}"
    
    # Verify the user is active
    assert "is_active" in me_data, "Response missing 'is_active' field"
    assert me_data["is_active"] is True, f"User is not active: is_active={me_data['is_active']}"
    
    # Verify the user is not a superuser
    assert "is_superuser" in me_data, "Response missing 'is_superuser' field"
    assert me_data["is_superuser"] is False, f"User is a superuser: is_superuser={me_data['is_superuser']}"
    
    # Verify the ID matches the registered user ID
    assert "id" in me_data, "Response missing 'id' field"
    assert me_data["id"] == registered_user["id"], f"ID mismatch: expected {registered_user['id']}, got {me_data['id']}"
