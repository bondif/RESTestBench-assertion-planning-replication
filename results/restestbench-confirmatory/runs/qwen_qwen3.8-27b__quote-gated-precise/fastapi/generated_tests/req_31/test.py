import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def test_change_password_with_wrong_current_password():
    # Step 1: Sign in using the built-in admin account to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 2: Attempt to change the currently authenticated user's password
    # Generate a random string that does not match the real password
    random_password = f"random_{uuid.uuid4().hex}"
    
    password_change_url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "current_password": random_password,
        "new_password": random_password
    }
    
    change_response = requests.patch(password_change_url, headers=headers, json=payload)
    
    # Assertions based on planned_assertions
    assert change_response.status_code == 400, f"Expected status 400, got {change_response.status_code}"
    
    response_body = change_response.json()
    assert "detail" in response_body, "Response body does not contain 'detail' key"
    assert response_body["detail"] == "Incorrect password", f"Expected detail 'Incorrect password', got {response_body['detail']}"
