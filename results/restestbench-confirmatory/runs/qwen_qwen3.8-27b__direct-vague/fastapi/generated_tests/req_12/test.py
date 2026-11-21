import pytest
import requests


def test_login_returns_valid_access_token():
    """
    Test that login works for admin@example.com / password123
    and returns a valid access token.
    """
    base_url = "http://localhost:8000"
    login_url = f"{base_url}/api/v1/login/access-token"
    
    # Prepare form data for OAuth2 password grant
    form_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": ""
    }
    
    # Make the login request
    response = requests.post(login_url, data=form_data)
    
    # Assert status code is 200
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}. Response: {response.text}"
    
    # Parse the response JSON
    response_data = response.json()
    
    # Assert response structure matches Token schema
    assert "access_token" in response_data, f"Response missing 'access_token' field. Response: {response_data}"
    assert "token_type" in response_data, f"Response missing 'token_type' field. Response: {response_data}"
    
    # Assert access_token is a non-empty string
    assert isinstance(response_data["access_token"], str), f"access_token should be a string, got {type(response_data['access_token'])}"
    assert len(response_data["access_token"]) > 0, "access_token should not be empty"
    
    # Assert token_type is 'bearer' (default per schema)
    assert response_data["token_type"] == "bearer", f"Expected token_type 'bearer', got '{response_data['token_type']}'"
    
    # Verify the token is valid by using it to call the test-token endpoint
    test_token_url = f"{base_url}/api/v1/login/test-token"
    headers = {
        "Authorization": f"Bearer {response_data['access_token']}"
    }
    
    token_response = requests.post(test_token_url, headers=headers)
    
    # Assert the token is valid (status 200)
    assert token_response.status_code == 200, f"Token validation failed. Expected 200, got {token_response.status_code}. Response: {token_response.text}"
    
    # Assert the response contains user data
    token_response_data = token_response.json()
    assert "email" in token_response_data, f"Token response missing 'email' field. Response: {token_response_data}"
    assert "id" in token_response_data, f"Token response missing 'id' field. Response: {token_response_data}"
    
    # Assert the email matches the logged-in user
    assert token_response_data["email"] == "admin@example.com", f"Expected email 'admin@example.com', got '{token_response_data['email']}'"
