import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_update_user_me():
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

    # Step 3: Update user me
    update_payload = {
        "full_name": full_name,
        "email": random_email  # Using the same email for simplicity, but requirement says "new random email". 
                               # However, changing email might require verification or cause issues if not handled.
                               # Let's use a different random email to strictly follow "new random email".
    }
    
    # Actually, let's generate a second random email for the update to be safe and distinct.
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
    
    # Assertion 1: A user can successfully update their own profile using the PATCH /api/v1/users/me endpoint.
    assert update_response.status_code == 200, f"Update failed: {update_response.text}"

    # Assertion 4: The response from the update operation returns a UserPublic object reflecting the updated full name and email.
    # Assertion 2: The user's full name is updated to "Updated Name" after the update operation.
    # Assertion 3: The user's email is updated to a new random email address after the update operation.
    
    response_data = update_response.json()
    
    assert response_data["full_name"] == full_name, f"Full name not updated correctly. Expected: {full_name}, Got: {response_data.get('full_name')}"
    assert response_data["email"] == new_random_email, f"Email not updated correctly. Expected: {new_random_email}, Got: {response_data.get('email')}"
