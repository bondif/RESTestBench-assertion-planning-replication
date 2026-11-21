import requests
import uuid
import pytest


def test_register_and_update_user_profile():
    base_url = "http://localhost:8000"
    
    # Generate random email and password
    random_suffix = str(uuid.uuid4())
    register_email = f"test_{random_suffix}@example.com"
    register_password = "TestPass123!"
    register_full_name = "Original Name"
    
    # Step 1: Register a new normal user
    register_url = f"{base_url}/api/v1/users/signup"
    register_payload = {
        "email": register_email,
        "password": register_password,
        "full_name": register_full_name
    }
    
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    # Step 2: Login to obtain access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": register_email,
        "password": register_password
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Step 3: Update the authenticated user's profile
    update_url = f"{base_url}/api/v1/users/me"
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
    assert update_response.status_code == 200, f"Update failed with status {update_response.status_code}: {update_response.text}"
    
    # Step 4: Verify the response body
    update_data = update_response.json()
    assert "email" in update_data, "Email field not found in update response"
    assert "full_name" in update_data, "Full name field not found in update response"
    
    assert update_data["email"] == new_email, f"Email mismatch: expected {new_email}, got {update_data['email']}"
    assert update_data["full_name"] == new_full_name, f"Full name mismatch: expected {new_full_name}, got {update_data['full_name']}"
