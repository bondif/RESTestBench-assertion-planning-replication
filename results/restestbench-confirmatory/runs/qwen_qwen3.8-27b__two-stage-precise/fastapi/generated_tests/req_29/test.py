import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_register_login_and_update_profile():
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
    
    # Assertion 1: The registration endpoint returns a successful response indicating the user was created.
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"

    # Step 2: Login to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assertion 2: The login endpoint returns a successful response containing an access token.
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    login_data_response = login_response.json()
    assert "access_token" in login_data_response, "Access token not found in login response"
    access_token = login_data_response["access_token"]

    # Step 3: Update the authenticated user's profile
    update_url = f"{BASE_URL}/api/v1/users/me"
    new_email = f"updated_{random_suffix}@example.com"
    new_full_name = "Updated Name"
    update_payload = {
        "email": new_email,
        "full_name": new_full_name
    }
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    update_response = requests.patch(update_url, json=update_payload, headers=headers)
    
    # Assertion 3: The update profile endpoint returns status code 200.
    assert update_response.status_code == 200, f"Update profile failed with status {update_response.status_code}: {update_response.text}"
    
    update_data = update_response.json()
    
    # Assertion 4: The response body of the update profile operation contains an 'email' field equal to the random email used in the update request.
    assert update_data.get("email") == new_email, f"Email mismatch: expected {new_email}, got {update_data.get('email')}"
    
    # Assertion 5: The response body of the update profile operation contains a 'full_name' field equal to "Updated Name".
    assert update_data.get("full_name") == new_full_name, f"Full name mismatch: expected {new_full_name}, got {update_data.get('full_name')}"
