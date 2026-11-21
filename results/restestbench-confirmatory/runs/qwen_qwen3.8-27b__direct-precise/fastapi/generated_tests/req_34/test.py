import pytest
import requests
import uuid
import random
import string


def generate_random_email():
    """Generate a random email address."""
    username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    domain = ''.join(random.choices(string.ascii_lowercase, k=5))
    return f"{username}@{domain}.com"


def generate_random_password():
    """Generate a random password with at least 8 characters."""
    characters = string.ascii_letters + string.digits + "!@#$%"
    return ''.join(random.choices(characters, k=12))


def generate_random_full_name():
    """Generate a random full name."""
    first_names = ["John", "Jane", "Alice", "Bob", "Charlie", "Diana", "Edward", "Fiona"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis"]
    first = random.choice(first_names)
    last = random.choice(last_names)
    return f"{first} {last}"


def test_register_and_login_user():
    """
    Test that a new user can be registered and then logged in successfully.
    
    Steps:
    1. Generate random email, password, and full name
    2. Register the user via /api/v1/users/signup
    3. Verify response status is 200
    4. Verify response body email matches generated email
    5. Verify response body full_name matches generated full name
    6. Login with the generated credentials
    7. Verify login response status is 200
    """
    base_url = "http://localhost:8000"
    
    # Generate random test data
    email = generate_random_email()
    password = generate_random_password()
    full_name = generate_random_full_name()
    
    # Step 1: Register the user
    register_url = f"{base_url}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    
    register_response = requests.post(
        register_url,
        json=register_payload,
        headers={"Content-Type": "application/json"}
    )
    
    # Verify registration response status is 200
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    # Parse registration response
    register_data = register_response.json()
    
    # Verify response body email equals generated email
    assert register_data["email"] == email, f"Email mismatch: expected {email}, got {register_data['email']}"
    
    # Verify response body full_name equals generated full name
    assert register_data["full_name"] == full_name, f"Full name mismatch: expected {full_name}, got {register_data['full_name']}"
    
    # Verify the response contains an id (UUID format)
    assert "id" in register_data, "Response does not contain 'id' field"
    # Validate UUID format
    uuid.UUID(register_data["id"])
    
    # Step 2: Login with the generated credentials
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    
    login_response = requests.post(
        login_url,
        data=login_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    # Verify login response status is 200
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    # Parse login response
    login_data_response = login_response.json()
    
    # Verify the response contains an access token
    assert "access_token" in login_data_response, "Login response does not contain 'access_token'"
    assert isinstance(login_data_response["access_token"], str), "access_token is not a string"
    assert len(login_data_response["access_token"]) > 0, "access_token is empty"
    
    # Verify token_type is present and is "bearer"
    assert "token_type" in login_data_response, "Login response does not contain 'token_type'"
    assert login_data_response["token_type"] == "bearer", f"Expected token_type 'bearer', got {login_data_response['token_type']}"
