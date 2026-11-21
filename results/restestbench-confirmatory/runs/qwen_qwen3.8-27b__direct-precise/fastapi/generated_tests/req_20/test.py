import pytest
import requests


def test_superuser_me_endpoint():
    """
    Authenticate as a superuser with username 'admin@example.com' and password 'password123'
    to obtain an access token, then retrieve the currently authenticated user's profile
    (the "me" resource). Verify the response body is present (non-empty). Verify the response
    JSON 'is_active' is True. Verify the response JSON 'is_superuser' is True. Verify the
    response JSON 'email' equals the configured first superuser.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Authenticate as superuser to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    # Extract access token
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    assert access_token, "Access token is empty"
    
    # Step 2: Retrieve the currently authenticated user's profile (me resource)
    me_url = f"{base_url}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    me_response = requests.get(me_url, headers=headers)
    
    # Verify the response was successful
    assert me_response.status_code == 200, f"Me endpoint failed with status {me_response.status_code}: {me_response.text}"
    
    # Verify the response body is present (non-empty)
    assert me_response.text, "Response body is empty"
    assert len(me_response.text) > 0, "Response body is empty"
    
    # Parse the JSON response
    me_data = me_response.json()
    
    # Verify the response JSON 'is_active' is True
    assert "is_active" in me_data, "'is_active' field not found in response"
    assert me_data["is_active"] is True, f"Expected 'is_active' to be True, got {me_data['is_active']}"
    
    # Verify the response JSON 'is_superuser' is True
    assert "is_superuser" in me_data, "'is_superuser' field not found in response"
    assert me_data["is_superuser"] is True, f"Expected 'is_superuser' to be True, got {me_data['is_superuser']}"
    
    # Verify the response JSON 'email' equals the configured first superuser
    assert "email" in me_data, "'email' field not found in response"
    assert me_data["email"] == "admin@example.com", f"Expected email to be 'admin@example.com', got {me_data['email']}"
