import pytest
import requests
import uuid
import string
import random


def generate_random_email():
    """Generate a random email address."""
    username = ''.join(random.choices(string.ascii_lowercase, k=10))
    domain = ''.join(random.choices(string.ascii_lowercase, k=5))
    return f"{username}@{domain}.com"


def generate_random_password(length=12):
    """Generate a random lowercase password."""
    return ''.join(random.choices(string.ascii_lowercase, k=length))


def test_normal_user_cannot_create_user():
    """
    Test that a normal user cannot create a new user via the create user endpoint.
    
    Steps:
    1. Register a new normal user
    2. Obtain an access token for that user
    3. Attempt to create a new user using the normal user's token
    4. Verify the response status is 403
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Register a new normal user
    normal_user_email = generate_random_email()
    normal_user_password = generate_random_password()
    
    register_url = f"{base_url}/api/v1/users/signup"
    register_payload = {
        "email": normal_user_email,
        "password": normal_user_password,
        "full_name": "Normal User"
    }
    
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    # Step 2: Obtain an access token for the normal user
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": normal_user_email,
        "password": normal_user_password
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Step 3: Attempt to create a new user using the normal user's token
    create_user_url = f"{base_url}/api/v1/users/"
    new_user_email = generate_random_email()
    new_user_password = generate_random_password()
    
    create_user_payload = {
        "email": new_user_email,
        "password": new_user_password
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    create_response = requests.post(create_user_url, json=create_user_payload, headers=headers)
    
    # Step 4: Verify the response status is 403
    assert create_response.status_code == 403, f"Expected status 403 but got {create_response.status_code}: {create_response.text}"
