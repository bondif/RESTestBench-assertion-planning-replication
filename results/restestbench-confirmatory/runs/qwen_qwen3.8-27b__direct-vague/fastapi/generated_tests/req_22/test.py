import pytest
import requests
import uuid
import time


def test_superuser_can_create_new_user():
    """
    Verify a superuser can create a new user.
    Check values in the response.
    Superuser credentials: ('admin@example.com' / 'password123')
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Login as superuser to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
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
    assert token_data.get("token_type", "bearer") == "bearer", "Token type should be bearer"
    
    # Step 2: Create a new user as superuser
    create_user_url = f"{base_url}/api/v1/users/"
    
    # Generate a unique email to avoid conflicts
    unique_suffix = str(uuid.uuid4())[:8]
    new_user_email = f"testuser_{unique_suffix}@example.com"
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
    assert create_response.status_code == 200, f"User creation failed with status {create_response.status_code}: {create_response.text}"
    
    # Step 3: Verify the response structure and values
    response_data = create_response.json()
    
    # Check required fields in UserPublic schema
    assert "email" in response_data, "Email field missing in response"
    assert "id" in response_data, "Id field missing in response"
    
    # Check that email matches what we sent
    assert response_data["email"] == new_user_email, f"Email mismatch: expected {new_user_email}, got {response_data['email']}"
    
    # Check that id is a valid UUID string
    try:
        uuid.UUID(response_data["id"])
    except ValueError:
        pytest.fail(f"Id is not a valid UUID: {response_data['id']}")
    
    # Check optional fields that should be present
    assert "is_active" in response_data, "is_active field missing in response"
    assert response_data["is_active"] == True, f"is_active should be True, got {response_data['is_active']}"
    
    assert "is_superuser" in response_data, "is_superuser field missing in response"
    assert response_data["is_superuser"] == False, f"is_superuser should be False, got {response_data['is_superuser']}"
    
    assert "full_name" in response_data, "full_name field missing in response"
    assert response_data["full_name"] == new_user_full_name, f"full_name mismatch: expected {new_user_full_name}, got {response_data['full_name']}"
    
    # Verify the user was actually created by fetching it
    get_user_url = f"{base_url}/api/v1/users/{response_data['id']}"
    get_response = requests.get(get_user_url, headers=headers)
    assert get_response.status_code == 200, f"Failed to fetch created user with status {get_response.status_code}: {get_response.text}"
    
    fetched_user = get_response.json()
    assert fetched_user["email"] == new_user_email, "Fetched user email does not match"
    assert fetched_user["id"] == response_data["id"], "Fetched user id does not match"
    assert fetched_user["full_name"] == new_user_full_name, "Fetched user full_name does not match"
    assert fetched_user["is_active"] == True, "Fetched user is_active should be True"
    assert fetched_user["is_superuser"] == False, "Fetched user is_superuser should be False"
