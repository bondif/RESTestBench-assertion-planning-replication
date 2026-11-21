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
    """Generate a random password that meets the minimum length requirement."""
    return 'password' + ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))


def test_register_delete_user_flow():
    """
    Test the complete flow of:
    1. Register a new user with random email and password
    2. Authenticate as superuser to get access token
    3. Delete the registered user using the superuser token
    4. Verify delete response status is 200
    5. Verify response body contains message "User deleted successfully"
    6. Verify user was actually deleted by attempting to login (should fail with 400)
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Register a new user with random email and password
    random_email = generate_random_email()
    random_password = generate_random_password()
    
    register_url = f"{base_url}/api/v1/users/signup"
    register_payload = {
        "email": random_email,
        "password": random_password,
        "full_name": "Test User"
    }
    
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    # Capture the created user's id
    user_data = register_response.json()
    assert "id" in user_data, "Response does not contain user id"
    user_id = user_data["id"]
    assert user_id, "User id is empty"
    
    # Step 2: Authenticate as superuser to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Superuser login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Response does not contain access_token"
    access_token = token_data["access_token"]
    assert access_token, "Access token is empty"
    
    # Step 3: Delete the registered user using the superuser token
    delete_url = f"{base_url}/api/v1/users/{user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    delete_response = requests.delete(delete_url, headers=headers)
    
    # Step 4: Verify delete response status is 200
    assert delete_response.status_code == 200, f"Delete failed with status {delete_response.status_code}: {delete_response.text}"
    
    # Step 5: Verify response body contains message "User deleted successfully"
    delete_data = delete_response.json()
    assert "message" in delete_data, "Response does not contain message field"
    assert delete_data["message"] == "User deleted successfully", f"Expected message 'User deleted successfully', got '{delete_data['message']}'"
    
    # Step 6: Verify user was actually deleted by attempting to login (should fail with 400)
    login_deleted_url = f"{base_url}/api/v1/login/access-token"
    login_deleted_data = {
        "username": random_email,
        "password": random_password
    }
    
    login_deleted_response = requests.post(login_deleted_url, data=login_deleted_data)
    assert login_deleted_response.status_code == 400, f"Expected login to fail with 400 for deleted user, got {login_deleted_response.status_code}: {login_deleted_response.text}"
