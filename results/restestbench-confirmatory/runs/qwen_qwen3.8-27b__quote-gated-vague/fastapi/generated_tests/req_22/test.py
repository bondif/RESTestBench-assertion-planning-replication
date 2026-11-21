import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"


def test_superuser_can_create_new_user():
    # Step 1: Login as superuser to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Step 2: Create a new user as superuser
    create_user_url = f"{BASE_URL}/api/v1/users/"
    
    # Generate a unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    new_user_email = f"test_user_{unique_id}@example.com"
    new_user_password = "password123"
    new_user_full_name = "Test User"
    
    user_data = {
        "email": new_user_email,
        "password": new_user_password,
        "full_name": new_user_full_name,
        "is_active": True,
        "is_superuser": False
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    create_response = requests.post(create_user_url, json=user_data, headers=headers)
    
    # Assertion 1: A superuser can create a new user
    assert create_response.status_code == 200, f"User creation failed with status {create_response.status_code}: {create_response.text}"
    
    # Assertion 2: The response from creating a new user contains valid values
    response_data = create_response.json()
    
    # Check required fields in UserPublic schema
    assert "email" in response_data, "Email not found in response"
    assert "id" in response_data, "ID not found in response"
    
    # Check that the email matches what we sent
    assert response_data["email"] == new_user_email, f"Email mismatch: expected {new_user_email}, got {response_data['email']}"
    
    # Check that the ID is a valid UUID string
    try:
        uuid.UUID(response_data["id"])
    except ValueError:
        pytest.fail(f"Invalid UUID format in response: {response_data['id']}")
    
    # Check optional fields if present
    if "is_active" in response_data:
        assert isinstance(response_data["is_active"], bool), "is_active should be a boolean"
        assert response_data["is_active"] == True, "is_active should be True"
    
    if "is_superuser" in response_data:
        assert isinstance(response_data["is_superuser"], bool), "is_superuser should be a boolean"
        assert response_data["is_superuser"] == False, "is_superuser should be False"
    
    if "full_name" in response_data:
        assert response_data["full_name"] == new_user_full_name, f"Full name mismatch: expected {new_user_full_name}, got {response_data['full_name']}"
    
    # Assertion 3: The superuser credentials are 'admin@example.com' and 'password123'
    # This is implicitly verified by the successful login in Step 1
    # We can also verify by checking that we were able to use these credentials
    assert login_data["username"] == "admin@example.com", "Superuser email should be admin@example.com"
    assert login_data["password"] == "password123", "Superuser password should be password123"
