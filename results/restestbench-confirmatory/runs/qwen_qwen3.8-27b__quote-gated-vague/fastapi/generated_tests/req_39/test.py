import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_registered_user_can_delete_own_account():
    # Generate unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    email = f"test_{unique_id}@example.com"
    password = "testpass123"
    full_name = "Test User"

    # Step 1: Register a new user
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200, f"Registration failed: {register_response.text}"
    user_data = register_response.json()
    assert "id" in user_data, "User ID not found in registration response"
    assert "email" in user_data, "Email not found in registration response"

    # Step 2: Login to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]

    # Step 3: Delete own account
    delete_url = f"{BASE_URL}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    delete_response = requests.delete(delete_url, headers=headers)
    assert delete_response.status_code == 200, f"Account deletion failed: {delete_response.text}"
    delete_data = delete_response.json()
    assert "message" in delete_data, "Message not found in deletion response"
