import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_read_me_endpoint():
    # Generate a unique email for the test user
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

    # Step 2: Login to get an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 3: Call the read me endpoint with the access token
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    me_response = requests.get(me_url, headers=headers)
    assert me_response.status_code == 200, f"Read me endpoint failed: {me_response.text}"

    me_data = me_response.json()

    # Assertions based on planned_assertions
    # 1. The email field in the response from GET /api/v1/users/me matches the email used to register the user.
    assert me_data.get("email") == email, f"Email mismatch: expected {email}, got {me_data.get('email')}"
    
    # 2. The is_active field in the response from GET /api/v1/users/me is true.
    assert me_data.get("is_active") is True, f"is_active is not true: {me_data.get('is_active')}"
    
    # 3. The is_superuser field in the response from GET /api/v1/users/me is false.
    assert me_data.get("is_superuser") is False, f"is_superuser is not false: {me_data.get('is_superuser')}"
