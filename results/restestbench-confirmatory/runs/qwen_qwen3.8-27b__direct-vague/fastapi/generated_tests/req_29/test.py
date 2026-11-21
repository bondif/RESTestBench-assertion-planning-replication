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


def test_update_user_me_with_full_name_and_new_email():
    """
    Test that a user can update themselves with full name "Updated Name" and a new random email.
    
    Steps:
    1. Register a new user
    2. Login to get access token
    3. Update user me with new full name and email
    4. Verify the update was successful
    """
    # Step 1: Register a new user
    new_email = generate_random_email()
    new_password = "Test1234!"
    register_payload = {
        "email": new_email,
        "password": new_password,
        "full_name": "Original Name"
    }
    
    register_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload
    )
    
    assert register_response.status_code == 200, f"Registration failed: {register_response.text}"
    registered_user = register_response.json()
    assert "id" in registered_user, "Registered user should have an id"
    assert registered_user["email"] == new_email, "Registered user email should match"
    assert registered_user["full_name"] == "Original Name", "Registered user full name should match"
    
    # Step 2: Login to get access token
    login_payload = {
        "username": new_email,
        "password": new_password
    }
    
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload
    )
    
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response should contain access_token"
    access_token = token_data["access_token"]
    
    # Step 3: Update user me with new full name and email
    updated_full_name = "Updated Name"
    updated_email = generate_random_email()
    
    update_payload = {
        "full_name": updated_full_name,
        "email": updated_email
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    update_response = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json=update_payload,
        headers=headers
    )
    
    assert update_response.status_code == 200, f"Update failed: {update_response.text}"
    updated_user = update_response.json()
    
    # Step 4: Verify the update was successful
    assert "id" in updated_user, "Updated user should have an id"
    assert updated_user["id"] == registered_user["id"], "Updated user id should match original"
    assert updated_user["full_name"] == updated_full_name, f"Full name should be '{updated_full_name}', got '{updated_user.get('full_name')}'"
    assert updated_user["email"] == updated_email, f"Email should be '{updated_email}', got '{updated_user.get('email')}'"
    
    # Verify by fetching the user again
    get_response = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers=headers
    )
    
    assert get_response.status_code == 200, f"Get user me failed: {get_response.text}"
    fetched_user = get_response.json()
    assert fetched_user["full_name"] == updated_full_name, "Fetched user full name should match updated value"
    assert fetched_user["email"] == updated_email, "Fetched user email should match updated value"
