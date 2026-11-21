import requests
import uuid
import pytest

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
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Create a new user
    create_user_url = f"{BASE_URL}/api/v1/users/"
    new_user_email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    new_user_password = "password123"
    new_user_full_name = "Test User"
    
    user_data = {
        "email": new_user_email,
        "password": new_user_password,
        "full_name": new_user_full_name
    }
    
    create_response = requests.post(create_user_url, json=user_data, headers=headers)
    
    # Assertions based on planned_assertions
    # 1. A superuser can successfully create a new user via the POST /api/v1/users/ endpoint.
    # 2. The response status code for creating a new user by a superuser is 200.
    assert create_response.status_code == 200, f"User creation failed with status {create_response.status_code}: {create_response.text}"
    
    response_data = create_response.json()
    
    # 3. The response body contains a valid 'id' field for the newly created user.
    assert "id" in response_data, "Response body does not contain 'id' field"
    # Validate that it's a valid UUID string
    try:
        uuid.UUID(response_data["id"])
    except ValueError:
        pytest.fail(f"Invalid UUID format for 'id': {response_data['id']}")
        
    # 4. The response body contains an 'email' field that matches the email provided in the request.
    assert "email" in response_data, "Response body does not contain 'email' field"
    assert response_data["email"] == new_user_email, f"Email mismatch: expected {new_user_email}, got {response_data['email']}"
    
    # 5. The response body contains an 'is_active' field that is true by default.
    assert "is_active" in response_data, "Response body does not contain 'is_active' field"
    assert response_data["is_active"] is True, f"Expected 'is_active' to be True, got {response_data['is_active']}"
    
    # 6. The response body contains an 'is_superuser' field that is false by default for a newly created non-superuser.
    assert "is_superuser" in response_data, "Response body does not contain 'is_superuser' field"
    assert response_data["is_superuser"] is False, f"Expected 'is_superuser' to be False, got {response_data['is_superuser']}"
