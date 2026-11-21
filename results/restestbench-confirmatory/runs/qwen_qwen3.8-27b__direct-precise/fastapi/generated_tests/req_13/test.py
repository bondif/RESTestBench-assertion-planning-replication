import pytest
import requests
import uuid


def test_login_with_incorrect_password():
    """
    Register a new user, then attempt to obtain an access token by logging in
    with the registered user's email but an incorrect password.
    Verify that the response status code is 400 and the detail message is
    'Incorrect email or password'.
    """
    base_url = "http://localhost:8000"
    
    # Generate unique test data
    unique_id = str(uuid.uuid4())
    email = f"test_{unique_id}@example.com"
    correct_password = "correct_password_123"
    incorrect_password = "wrong_password_456"
    full_name = "Test User"
    
    # Step 1: Register a new user
    register_url = f"{base_url}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": correct_password,
        "full_name": full_name
    }
    
    register_response = requests.post(register_url, json=register_payload)
    
    # Verify registration was successful
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    # Verify the response structure
    register_data = register_response.json()
    assert "email" in register_data, "Response should contain 'email' field"
    assert register_data["email"] == email, f"Email mismatch: expected {email}, got {register_data['email']}"
    assert "id" in register_data, "Response should contain 'id' field"
    
    # Step 2: Attempt to login with correct email but incorrect password
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": email,
        "password": incorrect_password,
        "scope": ""
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify the response status code is 400
    assert login_response.status_code == 400, f"Expected status code 400, got {login_response.status_code}: {login_response.text}"
    
    # Verify the detail message
    login_data_response = login_response.json()
    assert "detail" in login_data_response, "Response should contain 'detail' field"
    assert login_data_response["detail"] == "Incorrect email or password", \
        f"Expected detail message 'Incorrect email or password', got '{login_data_response['detail']}'"
