import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def generate_unique_username():
    return f"testuser_{uuid.uuid4().hex[:8]}"


def generate_unique_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def test_user_login_with_password_verification():
    """
    Test that user login with password verification works correctly.
    
    This test:
    1. Registers a new user with a known password
    2. Attempts to login with correct credentials - should succeed
    3. Attempts to login with incorrect password - should fail with 401
    4. Verifies the response structure and data types
    """
    # Generate unique test data
    username = generate_unique_username()
    email = generate_unique_email()
    password = "TestPassword123!"
    wrong_password = "WrongPassword456!"

    # Step 1: Register a new user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }

    register_response = requests.post(
        f"{BASE_URL}/users",
        json=register_payload,
        headers={"Content-Type": "application/json"}
    )

    # Verify registration was successful
    assert register_response.status_code == 201, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    register_data = register_response.json()
    assert "user" in register_data, "Registration response missing 'user' key"
    
    registered_user = register_data["user"]
    assert registered_user["username"] == username, f"Username mismatch: expected {username}, got {registered_user['username']}"
    assert registered_user["email"] == email, f"Email mismatch: expected {email}, got {registered_user['email']}"
    assert "token" in registered_user, "Registered user response missing 'token'"
    assert isinstance(registered_user["token"], str), "Token should be a string"
    assert len(registered_user["token"]) > 0, "Token should not be empty"

    # Step 2: Login with correct credentials
    login_payload_correct = {
        "user": {
            "email": email,
            "password": password
        }
    }

    login_response_correct = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload_correct,
        headers={"Content-Type": "application/json"}
    )

    # Verify login with correct password succeeds
    assert login_response_correct.status_code == 200, f"Login with correct password failed with status {login_response_correct.status_code}: {login_response_correct.text}"
    
    login_data_correct = login_response_correct.json()
    assert "user" in login_data_correct, "Login response missing 'user' key"
    
    logged_in_user = login_data_correct["user"]
    assert logged_in_user["username"] == username, f"Username mismatch after login: expected {username}, got {logged_in_user['username']}"
    assert logged_in_user["email"] == email, f"Email mismatch after login: expected {email}, got {logged_in_user['email']}"
    assert "token" in logged_in_user, "Logged in user response missing 'token'"
    assert isinstance(logged_in_user["token"], str), "Token should be a string"
    assert len(logged_in_user["token"]) > 0, "Token should not be empty"
    
    # Verify all required fields are present in the user object
    required_fields = ["bio", "email", "image", "token", "username"]
    for field in required_fields:
        assert field in logged_in_user, f"Missing required field '{field}' in login response"

    # Step 3: Login with incorrect password
    login_payload_wrong = {
        "user": {
            "email": email,
            "password": wrong_password
        }
    }

    login_response_wrong = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload_wrong,
        headers={"Content-Type": "application/json"}
    )

    # Verify login with wrong password fails
    assert login_response_wrong.status_code == 401, f"Login with wrong password should return 401, got {login_response_wrong.status_code}: {login_response_wrong.text}"

    # Step 4: Verify the token from login works for authenticated endpoints
    token = logged_in_user["token"]
    auth_headers = {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json"
    }

    get_user_response = requests.get(
        f"{BASE_URL}/user",
        headers=auth_headers
    )

    assert get_user_response.status_code == 200, f"GET /user with valid token failed with status {get_user_response.status_code}: {get_user_response.text}"
    
    get_user_data = get_user_response.json()
    assert "user" in get_user_data, "GET /user response missing 'user' key"
    assert get_user_data["user"]["username"] == username, f"Username mismatch in GET /user: expected {username}, got {get_user_data['user']['username']}"
    assert get_user_data["user"]["email"] == email, f"Email mismatch in GET /user: expected {email}, got {get_user_data['user']['email']}"
