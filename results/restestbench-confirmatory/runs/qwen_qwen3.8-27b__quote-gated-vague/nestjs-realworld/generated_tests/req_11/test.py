import pytest
import requests
import uuid


def test_user_login_with_password_verification():
    """
    Verify user login with password verification works correctly.
    """
    base_url = "http://localhost:3000/api"
    
    # Generate unique identifiers to avoid conflicts
    unique_id = str(uuid.uuid4())
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "SecurePass123!"
    
    # Step 1: Register a new user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    
    register_response = requests.post(f"{base_url}/users", json=register_payload)
    
    # Structural precondition: Registration should succeed to test login
    assert register_response.status_code == 201, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    # Step 2: Login with the registered user's credentials
    login_payload = {
        "user": {
            "email": email,
            "password": password
        }
    }
    
    login_response = requests.post(f"{base_url}/users/login", json=login_payload)
    
    # Assertion 1: The system supports user login functionality.
    # Evidence: Verify user login
    # Assertion 2: The login process involves password verification.
    # Evidence: with password verification
    # Assertion 3: The login functionality is expected to operate correctly.
    # Evidence: works correctly
    
    # Correct login should return 200 or 201
    assert login_response.status_code in [200, 201], f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    # Verify response structure contains user data
    response_data = login_response.json()
    assert "user" in response_data, "Login response does not contain 'user' key"
    
    user_data = response_data["user"]
    
    # Verify user data structure
    assert "email" in user_data, "User data does not contain 'email'"
    assert "token" in user_data, "User data does not contain 'token'"
    assert "username" in user_data, "User data does not contain 'username'"
    
    # Verify the returned user matches the logged-in user
    assert user_data["email"] == email, "Returned email does not match login email"
    assert user_data["username"] == username, "Returned username does not match registered username"
    
    # Verify token is present and non-empty (indicates successful authentication)
    assert user_data["token"], "Token is empty"
    
    # Step 3: Verify password verification by attempting login with wrong password
    wrong_password_payload = {
        "user": {
            "email": email,
            "password": "WrongPassword123!"
        }
    }
    
    wrong_password_response = requests.post(f"{base_url}/users/login", json=wrong_password_payload)
    
    # Incorrect password should result in 401 Unauthorized
    assert wrong_password_response.status_code == 401, f"Login with wrong password should return 401, but got {wrong_password_response.status_code}"
