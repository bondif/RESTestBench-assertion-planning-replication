import pytest
import requests
import uuid
import random
import string


def generate_random_email():
    """Generate a random email address."""
    random_string = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    return f"test_{random_string}@example.com"


def generate_random_password():
    """Generate a random password that meets the minimum length requirement (8 chars)."""
    # Generate a password with at least 8 characters
    password = ''.join(random.choices(string.ascii_letters + string.digits, k=16))
    return password


def test_register_login_and_retrieve_user():
    """
    Test scenario:
    1. Generate a random email and password
    2. Register a new user with those credentials
    3. Authenticate using the newly registered user's credentials to obtain an access token
    4. Use the access token to retrieve the created user by ID
    5. Verify the retrieval response status code is in the 200-299 range
    6. Verify the response body contains an 'email' field equal to the originally generated email
    7. Verify the 'id' field matches the created user's id
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Generate random email and password
    email = generate_random_email()
    password = generate_random_password()
    
    # Step 2: Register a new user
    register_url = f"{base_url}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    
    register_response = requests.post(register_url, json=register_payload)
    
    # Verify registration was successful
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    # Parse the registered user data
    registered_user = register_response.json()
    
    # Verify the registered user has the expected email
    assert registered_user["email"] == email, f"Registered email mismatch: expected {email}, got {registered_user['email']}"
    
    # Get the user ID from the registration response
    user_id = registered_user["id"]
    
    # Step 3: Authenticate using the newly registered user's credentials
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password,
        "grant_type": "password"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    # Parse the token response
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Verify access token is present
    assert access_token is not None, "Access token is missing from login response"
    
    # Step 4: Use the access token to retrieve the created user by ID
    read_user_url = f"{base_url}/api/v1/users/{user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    read_user_response = requests.get(read_user_url, headers=headers)
    
    # Step 5: Verify the retrieval response status code is in the 200-299 range
    assert 200 <= read_user_response.status_code <= 299, f"Read user failed with status {read_user_response.status_code}: {read_user_response.text}"
    
    # Step 6: Verify the response body contains an 'email' field equal to the originally generated email
    retrieved_user = read_user_response.json()
    assert "email" in retrieved_user, "Email field missing from retrieved user response"
    assert retrieved_user["email"] == email, f"Retrieved email mismatch: expected {email}, got {retrieved_user['email']}"
    
    # Step 7: Verify the 'id' field matches the created user's id
    assert "id" in retrieved_user, "ID field missing from retrieved user response"
    assert retrieved_user["id"] == user_id, f"Retrieved user ID mismatch: expected {user_id}, got {retrieved_user['id']}"
