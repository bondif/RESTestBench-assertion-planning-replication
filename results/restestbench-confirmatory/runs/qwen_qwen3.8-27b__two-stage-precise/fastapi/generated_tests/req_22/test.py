import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_superuser_create_user():
    # Step 1: Authenticate using superuser credentials
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assert login response status is in 200-299 range
    assert 200 <= login_response.status_code < 300, f"Login failed with status {login_response.status_code}"
    
    # Assert login response body contains 'access_token'
    login_body = login_response.json()
    assert "access_token" in login_body, "Login response does not contain 'access_token'"
    
    access_token = login_body["access_token"]
    
    # Step 2: Create a new user using the superuser token
    create_user_url = f"{BASE_URL}/api/v1/users/"
    generated_email = f"test_{uuid.uuid4().hex}@example.com"
    generated_password = "password123"
    
    create_user_payload = {
        "email": generated_email,
        "password": generated_password
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    create_user_response = requests.post(create_user_url, json=create_user_payload, headers=headers)
    
    # Assert create-user response status is in 200-299 range
    assert 200 <= create_user_response.status_code < 300, f"Create user failed with status {create_user_response.status_code}"
    
    # Assert create-user response body contains expected fields
    create_user_body = create_user_response.json()
    
    # Assert 'email' field equals the generated email
    assert "email" in create_user_body, "Create user response does not contain 'email'"
    assert create_user_body["email"] == generated_email, f"Email mismatch: expected {generated_email}, got {create_user_body['email']}"
    
    # Assert 'id' field is present
    assert "id" in create_user_body, "Create user response does not contain 'id'"
    
    # Assert 'is_active' field is true
    assert "is_active" in create_user_body, "Create user response does not contain 'is_active'"
    assert create_user_body["is_active"] is True, f"Expected is_active to be True, got {create_user_body['is_active']}"
