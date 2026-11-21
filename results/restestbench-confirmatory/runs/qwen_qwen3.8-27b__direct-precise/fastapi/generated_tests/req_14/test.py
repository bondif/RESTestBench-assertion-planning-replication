import pytest
import requests


def test_superuser_login_and_test_token():
    """
    Test that a superuser can authenticate and use the access token
    to call the test token endpoint, verifying the response contains
    the correct email.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Authenticate as superuser to obtain access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    # Parse the token response
    token_data = login_response.json()
    assert "access_token" in token_data, "Response does not contain 'access_token'"
    assert isinstance(token_data["access_token"], str), "'access_token' is not a string"
    assert len(token_data["access_token"]) > 0, "'access_token' is empty"
    
    access_token = token_data["access_token"]
    
    # Step 2: Use the access token to call the test token endpoint
    test_token_url = f"{base_url}/api/v1/login/test-token"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    test_token_response = requests.post(test_token_url, headers=headers)
    
    # Verify the response status code is 200
    assert test_token_response.status_code == 200, f"Test token endpoint failed with status {test_token_response.status_code}: {test_token_response.text}"
    
    # Verify the response JSON contains the field 'email' with value 'admin@example.com'
    response_json = test_token_response.json()
    assert "email" in response_json, "Response does not contain 'email' field"
    assert response_json["email"] == "admin@example.com", f"Expected email 'admin@example.com', got '{response_json['email']}'"
