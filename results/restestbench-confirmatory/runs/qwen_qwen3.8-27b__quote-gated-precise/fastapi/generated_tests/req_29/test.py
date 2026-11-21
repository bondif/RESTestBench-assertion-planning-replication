import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_register_and_update_user_profile():
    # Generate random email and password
    random_suffix = str(uuid.uuid4())
    email = f"test_{random_suffix}@example.com"
    password = "password123"
    full_name = "Original Name"

    # Step 1: Register a new normal user
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"

    # Step 2: Obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 3: Update the authenticated user's profile
    update_url = f"{BASE_URL}/api/v1/users/me"
    new_email = f"updated_{random_suffix}@example.com"
    new_full_name = "Updated Name"
    
    update_payload = {
        "email": new_email,
        "full_name": new_full_name
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    update_response = requests.patch(update_url, json=update_payload, headers=headers)
    
    # Planned assertions
    # 1. Verify the update operation returns status 200
    assert update_response.status_code == 200, f"Update failed with status {update_response.status_code}: {update_response.text}"
    
    # 2. Verify the response body has 'email' equal to the random email
    # 3. Verify the response body has 'full_name' equal to "Updated Name"
    response_body = update_response.json()
    assert response_body.get("email") == new_email, f"Email mismatch: expected {new_email}, got {response_body.get('email')}"
    assert response_body.get("full_name") == new_full_name, f"Full name mismatch: expected {new_full_name}, got {response_body.get('full_name')}"
