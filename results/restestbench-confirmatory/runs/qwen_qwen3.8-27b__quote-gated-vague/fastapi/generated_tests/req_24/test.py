import pytest
import requests
import uuid


BASE_URL = "http://localhost:8000"


def test_user_can_retrieve_themselves_by_id():
    # Step 1: Register a new user
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    password = "password123"
    full_name = "Test User"

    register_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }

    register_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload
    )
    assert register_response.status_code == 200, f"Registration failed: {register_response.text}"
    user_data = register_response.json()
    user_id = user_data["id"]
    assert user_id is not None, "User ID not returned after registration"

    # Step 2: Login to get access token
    login_payload = {
        "username": email,
        "password": password
    }

    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]
    assert access_token is not None, "Access token not returned after login"

    # Step 3: Retrieve user by ID
    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    retrieve_response = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers
    )
    assert retrieve_response.status_code == 200, f"Failed to retrieve user by ID: {retrieve_response.text}"
    retrieved_user = retrieve_response.json()

    # Step 4: Confirm the returned data
    assert retrieved_user["id"] == user_id, "Retrieved user ID does not match"
    assert retrieved_user["email"] == email, "Retrieved user email does not match"
    assert retrieved_user["full_name"] == full_name, "Retrieved user full name does not match"
