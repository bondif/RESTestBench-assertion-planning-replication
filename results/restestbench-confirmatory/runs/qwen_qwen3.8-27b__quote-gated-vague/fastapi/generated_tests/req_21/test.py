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
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    assert signup_response.status_code == 200, f"Signup failed: {signup_response.text}"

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

    # Step 3: Call the read me endpoint
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    me_response = requests.get(me_url, headers=headers)
    assert me_response.status_code == 200, f"Read me failed: {me_response.text}"

    profile = me_response.json()

    # Assertions based on planned_assertions
    # 1. The returned profile's email matches the registered email.
    assert profile.get("email") == email, f"Email mismatch: expected {email}, got {profile.get('email')}"
    
    # 2. The returned profile is active.
    assert profile.get("is_active") is True, f"Profile is not active: {profile.get('is_active')}"
    
    # 3. The returned profile is not a superuser.
    assert profile.get("is_superuser") is False, f"Profile is a superuser: {profile.get('is_superuser')}"
