import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_test_token():
    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    login_headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    login_response = requests.post(login_url, data=login_data, headers=login_headers)
    
    # Structural precondition: login must succeed to proceed
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Step 2: Use the access token to call the test token endpoint
    test_token_url = f"{BASE_URL}/api/v1/login/test-token"
    test_token_headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    test_token_response = requests.post(test_token_url, headers=test_token_headers)
    
    # Planned assertions:
    # 1. The response status code from the test token endpoint is 200.
    assert test_token_response.status_code == 200, f"Expected status 200, got {test_token_response.status_code}"
    
    # 2. The response JSON from the test token endpoint contains the field 'email' with the value 'admin@example.com'.
    response_json = test_token_response.json()
    assert "email" in response_json, "Response JSON does not contain 'email' field"
    assert response_json["email"] == "admin@example.com", f"Expected email 'admin@example.com', got '{response_json['email']}'"
