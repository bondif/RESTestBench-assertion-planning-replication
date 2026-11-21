import pytest
import requests
import uuid


def test_duplicate_user_creation_returns_400_without_id():
    base_url = "http://localhost:8000"
    
    # Step 1: Authenticate as superuser to obtain access token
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
    
    # Step 2: Generate a unique email and password for the new user
    unique_id = str(uuid.uuid4())
    user_email = f"testuser_{unique_id}@example.com"
    user_password = "password123"
    
    # Step 3: Create a new user via the create-user API
    create_user_url = f"{base_url}/api/v1/users/"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    user_data = {
        "email": user_email,
        "password": user_password
    }
    
    create_response = requests.post(create_user_url, json=user_data, headers=headers)
    assert create_response.status_code == 200, f"User creation failed with status {create_response.status_code}: {create_response.text}"
    
    # Step 4: Attempt to create another user with the same email and password
    duplicate_response = requests.post(create_user_url, json=user_data, headers=headers)
    
    # Assertions:
    # 1. Verify the response status for the duplicate-creation attempt is 400
    assert duplicate_response.status_code == 400, f"Expected status 400 for duplicate user creation, got {duplicate_response.status_code}: {duplicate_response.text}"
    
    # 2. Verify the response body of the duplicate-creation attempt does not contain the '_id' field
    try:
        response_body = duplicate_response.json()
        assert "_id" not in response_body, f"Response body should not contain '_id' field, but found: {response_body}"
    except ValueError:
        # If response is not valid JSON, check the raw text
        assert "_id" not in duplicate_response.text, f"Response text should not contain '_id' field, but found: {duplicate_response.text}"
