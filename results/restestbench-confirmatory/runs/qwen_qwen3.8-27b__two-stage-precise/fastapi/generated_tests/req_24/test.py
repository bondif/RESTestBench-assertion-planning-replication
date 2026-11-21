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
    return 'Pass' + ''.join(random.choices(string.ascii_letters + string.digits, k=10))


def test_register_login_and_read_user():
    email = generate_email()
    password = generate_password()

    # 1. Register user
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    register_response = requests.post(register_url, json=register_payload)
    
    # Assertion 1: Registration status code 200-299
    assert 200 <= register_response.status_code < 300, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    register_data = register_response.json()
    
    # Assertion 2: Registration response contains 'id'
    assert "id" in register_data, f"Registration response missing 'id' field: {register_data}"
    user_id = register_data["id"]

    # 2. Login
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assertion 3: Login status code 200-299
    assert 200 <= login_response.status_code < 300, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    login_data_resp = login_response.json()
    
    # Assertion 4: Login response contains 'access_token'
    assert "access_token" in login_data_resp, f"Login response missing 'access_token' field: {login_data_resp}"
    access_token = login_data_resp["access_token"]

    # 3. Read user by ID
    read_user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    read_user_response = requests.get(read_user_url, headers=headers)
    
    # Assertion 5: Read user status code 200-299
    assert 200 <= read_user_response.status_code < 300, f"Read user failed with status {read_user_response.status_code}: {read_user_response.text}"
    
    read_user_data = read_user_response.json()
    
    # Assertion 6: Read user response 'email' matches original
    assert "email" in read_user_data, f"Read user response missing 'email' field: {read_user_data}"
    assert read_user_data["email"] == email, f"Email mismatch: expected {email}, got {read_user_data['email']}"
    
    # Assertion 7: Read user response 'id' matches created user's id
    assert "id" in read_user_data, f"Read user response missing 'id' field: {read_user_data}"
    assert read_user_data["id"] == user_id, f"ID mismatch: expected {user_id}, got {read_user_data['id']}"
