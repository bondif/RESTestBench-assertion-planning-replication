import pytest
import requests
import uuid
import random
import string


def generate_random_email():
    """Generate a random email address."""
    random_string = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    return f"test_{random_string}@example.com"


def generate_random_password():
    """Generate a random password that meets the minimum length requirement."""
    return 'password' + ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))


def test_create_user_as_superuser():
    """
    Test that a superuser can create a new user and verify the response.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Authenticate using superuser credentials to obtain an access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    login_data_response = login_response.json()
    assert "access_token" in login_data_response, "Access token not found in login response"
    
    access_token = login_data_response["access_token"]
    
    # Step 2: Generate random email and password for the new user
    new_user_email = generate_random_email()
    new_user_password = generate_random_password()
    
    # Step 3: Create a new user using the superuser token
    create_user_url = f"{base_url}/api/v1/users/"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    user_data = {
        "email": new_user_email,
        "password": new_user_password
    }
    
    create_response = requests.post(create_user_url, json=user_data, headers=headers)
    
    # Verify the create-user request succeeds (response status is in the 200-299 range)
    assert 200 <= create_response.status_code < 300, f"Create user failed with status {create_response.status_code}: {create_response.text}"
    
    # Step 4: Verify the response body contains the expected fields
    response_data = create_response.json()
    
    # Verify 'email' field equals the generated email
    assert "email" in response_data, "Email field not found in response"
    assert response_data["email"] == new_user_email, f"Email mismatch: expected {new_user_email}, got {response_data['email']}"
    
    # Verify 'id' field is present
    assert "id" in response_data, "ID field not found in response"
    assert response_data["id"] is not None, "ID field is None"
    
    # Verify 'is_active' is true
    assert "is_active" in response_data, "is_active field not found in response"
    assert response_data["is_active"] is True, f"is_active should be True, got {response_data['is_active']}"
