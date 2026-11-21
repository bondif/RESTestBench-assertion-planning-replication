import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_duplicate_admin_user_creation_rejected():
    # Login as admin to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Test 1: Creating a user with the email 'admin@example.com' via POST /api/v1/users/
    create_user_url = f"{BASE_URL}/api/v1/users/"
    user_payload = {
        "email": "admin@example.com",
        "password": "password123",
        "full_name": "Admin Duplicate"
    }
    create_response = requests.post(create_user_url, json=user_payload, headers=headers)
    assert create_response.status_code >= 400, f"Expected non-2xx status code, got {create_response.status_code}"

    # Test 2: Creating a user with the email 'admin@example.com' via POST /api/v1/users/signup
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "admin@example.com",
        "password": "password123",
        "full_name": "Admin Duplicate Signup"
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    assert signup_response.status_code >= 400, f"Expected non-2xx status code, got {signup_response.status_code}"
