import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_user_can_retrieve_themselves_by_id():
    # Step 1: Register a new user
    email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    password = "password123"
    full_name = "Test User"

    register_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }

    register_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload
    )
    
    # Structural precondition: registration should succeed to get a user ID
    assert register_response.status_code == 200, f"Registration failed: {register_response.text}"
    
    user_data = register_response.json()
    user_id = user_data["id"]
    
    # Step 2: Login to get an access token
    login_payload = {
        "username": email,
        "password": password
    }
    
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload
    )
    
    # Structural precondition: login should succeed to get a token
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Step 3: Retrieve user by ID
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    retrieve_response = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers
    )
    
    # Planned Assertion 2: The response from retrieving a user by their own ID returns a 200 status code.
    assert retrieve_response.status_code == 200, f"Expected 200, got {retrieve_response.status_code}: {retrieve_response.text}"
    
    retrieved_user = retrieve_response.json()
    
    # Planned Assertion 3: The returned user data contains an 'id' field that matches the user's ID used in the request.
    assert "id" in retrieved_user, "Response does not contain 'id' field"
    assert retrieved_user["id"] == user_id, f"ID mismatch: expected {user_id}, got {retrieved_user['id']}"
    
    # Planned Assertion 4: The returned user data contains an 'email' field that matches the user's email address.
    assert "email" in retrieved_user, "Response does not contain 'email' field"
    assert retrieved_user["email"] == email, f"Email mismatch: expected {email}, got {retrieved_user['email']}"
