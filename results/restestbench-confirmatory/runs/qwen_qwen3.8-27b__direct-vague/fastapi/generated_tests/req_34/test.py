import pytest
import requests
import uuid
import time


def test_register_new_user():
    """
    Test that registering a new user works as expected.
    
    This test:
    1. Generates a unique email and password for the new user
    2. Sends a POST request to /api/v1/users/signup with the user data
    3. Verifies the response status code is 200
    4. Verifies the response contains the expected UserPublic schema fields
    5. Verifies the returned email matches the one we sent
    6. Verifies the returned id is a valid UUID
    """
    base_url = "http://localhost:8000"
    
    # Generate unique test data
    unique_id = str(uuid.uuid4())
    email = f"test_user_{unique_id}@example.com"
    password = "TestPass123!"
    full_name = "Test User"
    
    # Prepare the request payload
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    
    # Send the registration request
    response = requests.post(
        f"{base_url}/api/v1/users/signup",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    # Verify status code
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}. Response: {response.text}"
    
    # Parse the response
    data = response.json()
    
    # Verify the response structure matches UserPublic schema
    # Required fields: email, id
    assert "email" in data, "Response missing required field 'email'"
    assert "id" in data, "Response missing required field 'id'"
    
    # Verify email matches what we sent
    assert data["email"] == email, f"Expected email '{email}', got '{data['email']}'"
    
    # Verify id is a valid UUID string
    try:
        uuid.UUID(data["id"])
    except ValueError:
        pytest.fail(f"Response 'id' field is not a valid UUID: {data['id']}")
    
    # Verify optional fields if present
    if "is_active" in data:
        assert isinstance(data["is_active"], bool), "Field 'is_active' should be a boolean"
    
    if "is_superuser" in data:
        assert isinstance(data["is_superuser"], bool), "Field 'is_superuser' should be a boolean"
    
    if "full_name" in data:
        assert data["full_name"] == full_name, f"Expected full_name '{full_name}', got '{data['full_name']}'"
    
    # Verify the user can now log in with the registered credentials
    login_payload = {
        "username": email,
        "password": password
    }
    
    login_response = requests.post(
        f"{base_url}/api/v1/login/access-token",
        data=login_payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    assert login_response.status_code == 200, f"Login failed after registration. Status: {login_response.status_code}, Response: {login_response.text}"
    
    login_data = login_response.json()
    assert "access_token" in login_data, "Login response missing 'access_token'"
    assert isinstance(login_data["access_token"], str), "'access_token' should be a string"
    assert len(login_data["access_token"]) > 0, "'access_token' should not be empty"
