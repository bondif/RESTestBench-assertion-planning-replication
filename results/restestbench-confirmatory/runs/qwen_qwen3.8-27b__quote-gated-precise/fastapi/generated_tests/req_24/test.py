import uuid
import random
import string
import requests
import pytest

BASE_URL = "http://localhost:8000"


def generate_email():
    random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    return f"test_{random_str}@example.com"


def generate_password():
    # Password must be at least 8 characters and at most 40
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(random.choices(chars, k=16))


def test_register_login_and_retrieve_user():
    # 1. Generate random email and password
    email = generate_email()
    password = generate_password()

    # 2. Register a new user
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    register_response = requests.post(register_url, json=register_payload)
    
    # Structural precondition: Registration should succeed to proceed
    assert register_response.status_code == 200, f"Registration failed: {register_response.text}"
    
    created_user = register_response.json()
    user_id = created_user.get("id")
    assert user_id is not None, "Created user ID is missing"

    # 3. Authenticate to obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Structural precondition: Login should succeed to proceed
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token is missing"

    # 4. Retrieve the created user by ID using the access token
    retrieve_url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    retrieve_response = requests.get(retrieve_url, headers=headers)

    # 5. Verify assertions based on planned_assertions
    
    # Claim: The retrieval response status code is in the 200-299 range.
    assert 200 <= retrieve_response.status_code <= 299, \
        f"Expected status code in 200-299 range, got {retrieve_response.status_code}"

    # Parse response body
    response_body = retrieve_response.json()

    # Claim: The response body contains an 'email' field equal to the originally generated email.
    assert "email" in response_body, "Response body does not contain 'email' field"
    assert response_body["email"] == email, \
        f"Email mismatch: expected {email}, got {response_body['email']}"

    # Claim: The response body contains an 'id' field that matches the created user's id.
    assert "id" in response_body, "Response body does not contain 'id' field"
    assert response_body["id"] == user_id, \
        f"ID mismatch: expected {user_id}, got {response_body['id']}"
