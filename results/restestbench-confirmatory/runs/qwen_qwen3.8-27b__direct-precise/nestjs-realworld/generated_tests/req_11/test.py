import pytest
import requests


def test_user_registration_and_login_with_argon2_verification():
    """
    Test that:
    1. A user can be created with username 'logintest1', email 'logintest1@test.com', password 'correctpass123'
    2. POST /users/login with correct credentials returns 201 with user object containing matching email, username, and a valid token
    3. POST /users/login with wrong password returns 401 (unauthorized)
    """
    base_url = "http://localhost:3000/api"
    
    # Step 1: Create a user
    register_payload = {
        "user": {
            "username": "logintest1",
            "email": "logintest1@test.com",
            "password": "correctpass123"
        }
    }
    
    register_response = requests.post(f"{base_url}/users", json=register_payload)
    
    # Verify user creation was successful
    assert register_response.status_code == 201, f"Expected 201 for user registration, got {register_response.status_code}: {register_response.text}"
    
    register_data = register_response.json()
    assert "user" in register_data, "Response should contain 'user' object"
    
    created_user = register_data["user"]
    assert created_user["username"] == "logintest1", f"Expected username 'logintest1', got '{created_user['username']}'"
    assert created_user["email"] == "logintest1@test.com", f"Expected email 'logintest1@test.com', got '{created_user['email']}'"
    assert "token" in created_user, "Created user should have a token"
    assert isinstance(created_user["token"], str), "Token should be a string"
    assert len(created_user["token"]) > 0, "Token should not be empty"
    
    # Step 2: Login with correct credentials
    login_payload_correct = {
        "user": {
            "email": "logintest1@test.com",
            "password": "correctpass123"
        }
    }
    
    login_response_correct = requests.post(f"{base_url}/users/login", json=login_payload_correct)
    
    # Verify login with correct password returns 201
    assert login_response_correct.status_code == 201, f"Expected 201 for correct login, got {login_response_correct.status_code}: {login_response_correct.text}"
    
    login_data_correct = login_response_correct.json()
    assert "user" in login_data_correct, "Login response should contain 'user' object"
    
    logged_in_user = login_data_correct["user"]
    assert logged_in_user["email"] == "logintest1@test.com", f"Expected email 'logintest1@test.com', got '{logged_in_user['email']}'"
    assert logged_in_user["username"] == "logintest1", f"Expected username 'logintest1', got '{logged_in_user['username']}'"
    assert "token" in logged_in_user, "Logged in user should have a token"
    assert isinstance(logged_in_user["token"], str), "Token should be a string"
    assert len(logged_in_user["token"]) > 0, "Token should not be empty"
    
    # Step 3: Login with wrong password
    login_payload_wrong = {
        "user": {
            "email": "logintest1@test.com",
            "password": "wrongpass456"
        }
    }
    
    login_response_wrong = requests.post(f"{base_url}/users/login", json=login_payload_wrong)
    
    # Verify login with wrong password returns 401
    assert login_response_wrong.status_code == 401, f"Expected 401 for wrong password login, got {login_response_wrong.status_code}: {login_response_wrong.text}"
