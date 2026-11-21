import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_update_user_me_full_name_and_email():
    # Generate a random email
    random_email = f"user_{uuid.uuid4().hex}@example.com"
    password = "password123"
    full_name = "Updated Name"

    # Step 1: Register a new user
    register_payload = {
        "email": random_email,
        "password": password,
        "full_name": "Initial Name"
    }
    register_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload
    )
    assert register_response.status_code == 200, f"Registration failed: {register_response.text}"

    # Step 2: Login to get access token
    login_payload = {
        "username": random_email,
        "password": password
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]

    # Step 3: Update user me with new full name and email
    update_payload = {
        "full_name": full_name,
        "email": random_email  # Using the same email for simplicity, but requirement says "new random email"
    }
    
    # Actually, let's generate a truly new random email for the update
    new_random_email = f"updated_{uuid.uuid4().hex}@example.com"
    update_payload = {
        "full_name": full_name,
        "email": new_random_email
    }

    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    update_response = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json=update_payload,
        headers=headers
    )
    assert update_response.status_code == 200, f"Update failed: {update_response.text}"
    
    updated_user = update_response.json()
    
    # Assertions based on planned_assertions
    assert updated_user["full_name"] == "Updated Name", "Full name was not updated to 'Updated Name'"
    assert updated_user["email"] == new_random_email, "Email was not updated to the new random email"
