import pytest
import requests


def test_login_and_get_current_user():
    base_url = "http://localhost:8000"
    
    # Step 1: Authenticate using superuser credentials
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login response
    assert login_response.status_code == 200, f"Expected status code 200, got {login_response.status_code}"
    
    login_json = login_response.json()
    
    # Verify token_type field
    assert "token_type" in login_json, "Response does not contain 'token_type' field"
    assert login_json["token_type"] == "bearer", f"Expected token_type to be 'bearer', got '{login_json['token_type']}'"
    
    # Verify access_token field is not empty
    assert "access_token" in login_json, "Response does not contain 'access_token' field"
    assert login_json["access_token"] is not None, "access_token is None"
    assert isinstance(login_json["access_token"], str), "access_token is not a string"
    assert len(login_json["access_token"]) > 0, "access_token is empty"
    
    access_token = login_json["access_token"]
    
    # Step 2: Call the protected GET /api/v1/users/me endpoint with the token
    me_url = f"{base_url}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    me_response = requests.get(me_url, headers=headers)
    
    # Verify the response status code
    assert me_response.status_code == 200, f"Expected status code 200, got {me_response.status_code}"
    
    # Verify the response contains the user's email
    me_json = me_response.json()
    
    assert "email" in me_json, "Response does not contain 'email' field"
    assert me_json["email"] == "admin@example.com", f"Expected email to be 'admin@example.com', got '{me_json['email']}'"
