import requests
import uuid
import pytest


def test_register_and_retrieve_user():
    base_url = "http://localhost:8000"
    
    # Step 1: Authenticate as superuser to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    assert access_token, "Access token is empty"
    
    # Step 2: Register a new normal user
    register_url = f"{base_url}/api/v1/users/signup"
    # Generate a unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    new_user_email = f"test_user_{unique_id}@example.com"
    new_user_password = "password123"
    new_user_full_name = "Test User"
    
    register_data = {
        "email": new_user_email,
        "password": new_user_password,
        "full_name": new_user_full_name
    }
    
    register_response = requests.post(register_url, json=register_data)
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    created_user = register_response.json()
    assert "id" in created_user, "Created user response does not contain 'id'"
    assert "email" in created_user, "Created user response does not contain 'email'"
    
    created_user_id = created_user["id"]
    created_user_email = created_user["email"]
    
    # Verify the created user's email matches what we sent
    assert created_user_email == new_user_email, f"Email mismatch: expected {new_user_email}, got {created_user_email}"
    
    # Step 3: Retrieve the registered user by ID using superuser access token
    retrieve_url = f"{base_url}/api/v1/users/{created_user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    retrieve_response = requests.get(retrieve_url, headers=headers)
    
    # Verify HTTP response status is a success (200-299 range)
    assert 200 <= retrieve_response.status_code <= 299, f"Retrieve user failed with status {retrieve_response.status_code}: {retrieve_response.text}"
    
    # Verify response body
    retrieved_user = retrieve_response.json()
    
    # Verify 'email' field equals the email of the user that was created
    assert "email" in retrieved_user, "Retrieved user response does not contain 'email'"
    assert retrieved_user["email"] == new_user_email, f"Email mismatch: expected {new_user_email}, got {retrieved_user['email']}"
    
    # Verify 'id' matches the created user's id
    assert "id" in retrieved_user, "Retrieved user response does not contain 'id'"
    assert retrieved_user["id"] == created_user_id, f"ID mismatch: expected {created_user_id}, got {retrieved_user['id']}"
    
    # Verify 'is_active' is true
    assert "is_active" in retrieved_user, "Retrieved user response does not contain 'is_active'"
    assert retrieved_user["is_active"] is True, f"Expected is_active to be True, got {retrieved_user['is_active']}"
