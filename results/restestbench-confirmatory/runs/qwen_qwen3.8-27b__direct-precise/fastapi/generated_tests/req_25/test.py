import pytest
import requests
import uuid


def test_normal_user_cannot_access_other_user_by_id():
    base_url = "http://localhost:8000"
    
    # Step 1: Register a new normal user
    email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    password = "TestPass123!"
    full_name = "Test User"
    
    register_url = f"{base_url}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    # Step 2: Obtain an access token via the authentication endpoint
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Step 3: Generate a random UUID that is not the authenticated user's ID
    random_user_id = str(uuid.uuid4())
    
    # Step 4: Attempt to retrieve a user by ID using the random UUID
    user_url = f"{base_url}/api/v1/users/{random_user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    user_response = requests.get(user_url, headers=headers)
    
    # Step 5: Verify the response status is 403
    assert user_response.status_code == 403, f"Expected status 403 but got {user_response.status_code}: {user_response.text}"
    
    # Step 6: Verify the response body equals {"detail": "The user doesn't have enough privileges"}
    response_body = user_response.json()
    assert response_body == {"detail": "The user doesn't have enough privileges"}, f"Expected response body {{'detail': 'The user doesn't have enough privileges'}} but got {response_body}"
