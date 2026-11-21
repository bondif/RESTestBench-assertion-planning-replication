import pytest
import requests
import uuid


def test_user_can_retrieve_himself_with_his_id():
    """
    Test that a user can retrieve himself with his id.
    1. Register a new user
    2. Login to get access token
    3. Retrieve user by id using the token
    4. Confirm the returned data matches the registered user
    """
    base_url = "http://localhost:8000"
    
    # Generate unique test data
    test_email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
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
    assert register_response.status_code == 200, f"Registration failed: {register_response.text}"
    
    registered_user = register_response.json()
    assert "id" in registered_user, "Registered user response missing 'id'"
    assert "email" in registered_user, "Registered user response missing 'email'"
    assert registered_user["email"] == test_email, "Registered user email mismatch"
    
    user_id = registered_user["id"]
    
    # Step 2: Login to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": test_email,
        "password": test_password
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response missing 'access_token'"
    access_token = token_data["access_token"]
    
    # Step 3: Retrieve user by id using the token
    user_by_id_url = f"{base_url}/api/v1/users/{user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    user_response = requests.get(user_by_id_url, headers=headers)
    assert user_response.status_code == 200, f"Failed to retrieve user by id: {user_response.text}"
    
    # Step 4: Confirm the returned data
    retrieved_user = user_response.json()
    
    # Check required fields
    assert "id" in retrieved_user, "Retrieved user missing 'id'"
    assert "email" in retrieved_user, "Retrieved user missing 'email'"
    
    # Verify the id matches
    assert retrieved_user["id"] == user_id, f"User id mismatch: expected {user_id}, got {retrieved_user['id']}"
    
    # Verify the email matches
    assert retrieved_user["email"] == test_email, f"User email mismatch: expected {test_email}, got {retrieved_user['email']}"
    
    # Verify full_name if present
    if "full_name" in retrieved_user:
        assert retrieved_user["full_name"] == test_full_name, f"User full_name mismatch: expected {test_full_name}, got {retrieved_user['full_name']}"
    
    # Verify is_active field
    if "is_active" in retrieved_user:
        assert isinstance(retrieved_user["is_active"], bool), "is_active should be a boolean"
    
    # Verify is_superuser field
    if "is_superuser" in retrieved_user:
        assert isinstance(retrieved_user["is_superuser"], bool), "is_superuser should be a boolean"
