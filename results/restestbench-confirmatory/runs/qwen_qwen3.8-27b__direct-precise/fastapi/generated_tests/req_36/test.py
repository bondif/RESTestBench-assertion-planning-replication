import pytest
import requests
import uuid
import random
import string

BASE_URL = "http://localhost:8000"


def generate_random_email():
    """Generate a random email address."""
    random_string = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    return f"test_{random_string}@example.com"


def generate_random_password():
    """Generate a random password that meets the minimum length requirement."""
    return 'password' + ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))


def test_register_and_update_user():
    """
    Test scenario:
    1. Register a new user with a random email and password
    2. Authenticate as superuser to obtain access token
    3. Update the registered user by id to set full_name to "Updated_full_name"
    4. Verify update response status is 200
    5. Verify response body contains full_name equal to "Updated_full_name"
    6. Re-fetch the user by id to verify the update persisted
    """
    
    # Step 1: Register a new user with random email and password
    random_email = generate_random_email()
    random_password = generate_random_password()
    
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {
        "email": random_email,
        "password": random_password,
        "full_name": "Original Name"
    }
    
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    registered_user = register_response.json()
    assert "id" in registered_user, "Registered user response missing 'id'"
    assert "email" in registered_user, "Registered user response missing 'email'"
    assert registered_user["email"] == random_email, "Registered user email does not match"
    
    user_id = registered_user["id"]
    
    # Step 2: Authenticate as superuser to obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response missing 'access_token'"
    
    access_token = token_data["access_token"]
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    # Step 3: Update the registered user by id to set full_name to "Updated_full_name"
    update_url = f"{BASE_URL}/api/v1/users/{user_id}"
    update_payload = {
        "full_name": "Updated_full_name"
    }
    
    update_response = requests.patch(update_url, json=update_payload, headers=headers)
    
    # Step 4: Verify update response status is 200
    assert update_response.status_code == 200, f"Update failed with status {update_response.status_code}: {update_response.text}"
    
    # Step 5: Verify response body contains full_name equal to "Updated_full_name"
    updated_user = update_response.json()
    assert "full_name" in updated_user, "Updated user response missing 'full_name'"
    assert updated_user["full_name"] == "Updated_full_name", f"Expected full_name to be 'Updated_full_name', got '{updated_user['full_name']}'"
    
    # Step 6: Re-fetch the user by id to verify the update persisted
    fetch_url = f"{BASE_URL}/api/v1/users/{user_id}"
    fetch_response = requests.get(fetch_url, headers=headers)
    
    assert fetch_response.status_code == 200, f"Fetch user failed with status {fetch_response.status_code}: {fetch_response.text}"
    
    fetched_user = fetch_response.json()
    assert "full_name" in fetched_user, "Fetched user response missing 'full_name'"
    assert fetched_user["full_name"] == "Updated_full_name", f"Expected persisted full_name to be 'Updated_full_name', got '{fetched_user['full_name']}'"
    assert fetched_user["id"] == user_id, "Fetched user id does not match"
    assert fetched_user["email"] == random_email, "Fetched user email does not match"
