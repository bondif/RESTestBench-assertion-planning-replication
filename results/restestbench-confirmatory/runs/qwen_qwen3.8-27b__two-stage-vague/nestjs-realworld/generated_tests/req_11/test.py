import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def test_user_login_with_password_verification():
    # Generate unique identifiers to avoid conflicts
    unique_id = str(uuid.uuid4())
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "SecurePass123!"
    wrong_password = "WrongPass123!"
    non_existent_email = f"nonexistent_{unique_id}@example.com"

    # Step 1: Register a new user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    register_response = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_response.status_code == 201, f"Registration failed: {register_response.text}"

    # Step 2: Login with valid credentials
    login_payload = {
        "user": {
            "email": email,
            "password": password
        }
    }
    login_response = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    
    # Assertion 1: POST /users/login with valid credentials returns a 200 status code.
    assert login_response.status_code == 200, f"Expected 200, got {login_response.status_code}: {login_response.text}"
    
    # Assertion 2: POST /users/login with valid credentials returns a response body containing a 'user' object.
    response_data = login_response.json()
    assert "user" in response_data, f"Response body missing 'user' object: {response_data}"
    
    user_obj = response_data["user"]
    
    # Assertion 3: The 'user' object in the login response contains a 'token' field.
    assert "token" in user_obj, f"User object missing 'token' field: {user_obj}"
    
    # Assertion 4: The 'user' object in the login response contains a 'username' field matching the registered username.
    assert "username" in user_obj, f"User object missing 'username' field: {user_obj}"
    assert user_obj["username"] == username, f"Username mismatch: expected {username}, got {user_obj['username']}"
    
    # Assertion 5: The 'user' object in the login response contains an 'email' field matching the registered email.
    assert "email" in user_obj, f"User object missing 'email' field: {user_obj}"
    assert user_obj["email"] == email, f"Email mismatch: expected {email}, got {user_obj['email']}"

    # Step 3: Login with incorrect password
    wrong_password_payload = {
        "user": {
            "email": email,
            "password": wrong_password
        }
    }
    wrong_password_response = requests.post(f"{BASE_URL}/users/login", json=wrong_password_payload)
    
    # Assertion 6: POST /users/login with an incorrect password returns a 401 status code.
    assert wrong_password_response.status_code == 401, f"Expected 401 for wrong password, got {wrong_password_response.status_code}: {wrong_password_response.text}"

    # Step 4: Login with non-existent email
    non_existent_email_payload = {
        "user": {
            "email": non_existent_email,
            "password": password
        }
    }
    non_existent_email_response = requests.post(f"{BASE_URL}/users/login", json=non_existent_email_payload)
    
    # Assertion 7: POST /users/login with a non-existent email returns a 401 status code.
    assert non_existent_email_response.status_code == 401, f"Expected 401 for non-existent email, got {non_existent_email_response.status_code}: {non_existent_email_response.text}"
