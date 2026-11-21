import pytest
import requests


def test_token_endpoint_returns_user_email():
    """
    Verify the test token endpoint works and its response includes the user's email.
    
    Steps:
    1. Log in to get an access token
    2. Use the access token to call the test-token endpoint
    3. Verify the response contains the user's email
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Login to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response missing 'access_token'"
    assert token_data["access_token"], "Access token is empty"
    
    access_token = token_data["access_token"]
    
    # Step 2: Call the test-token endpoint with the access token
    test_token_url = f"{base_url}/api/v1/login/test-token"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    test_token_response = requests.post(test_token_url, headers=headers)
    
    # Verify the test-token endpoint returned success
    assert test_token_response.status_code == 200, f"Test token endpoint failed with status {test_token_response.status_code}: {test_token_response.text}"
    
    # Step 3: Verify the response includes the user's email
    response_data = test_token_response.json()
    
    # Check that the response has the expected structure
    assert "email" in response_data, f"Response missing 'email' field. Got: {response_data}"
    
    # Verify the email is a string and matches the expected format
    assert isinstance(response_data["email"], str), "Email field is not a string"
    assert response_data["email"] == "admin@example.com", f"Expected email 'admin@example.com', got '{response_data['email']}'"
    
    # Verify other expected fields from UserPublic schema
    assert "id" in response_data, "Response missing 'id' field"
    assert isinstance(response_data["id"], str), "ID field is not a string"
    
    # Verify the email format is valid (contains @)
    assert "@" in response_data["email"], "Email does not contain '@'"
