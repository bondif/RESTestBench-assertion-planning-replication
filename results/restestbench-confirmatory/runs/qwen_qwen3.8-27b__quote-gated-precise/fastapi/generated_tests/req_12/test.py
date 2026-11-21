import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_login_and_get_me():
    # Step 1: Authenticate using superuser credentials
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Assertion 1: The login request using superuser credentials returns a 200 status code.
    assert login_response.status_code == 200, f"Expected status code 200, but got {login_response.status_code}"
    
    # Parse the login response
    login_data_response = login_response.json()
    
    # Assertion 2: The login response contains a 'token_type' field equal to 'bearer'.
    assert "token_type" in login_data_response, "Response does not contain 'token_type' field"
    assert login_data_response["token_type"] == "bearer", f"Expected token_type to be 'bearer', but got {login_data_response['token_type']}"
    
    # Assertion 3: The login response contains a non-empty 'access_token' field.
    assert "access_token" in login_data_response, "Response does not contain 'access_token' field"
    access_token = login_data_response["access_token"]
    assert access_token is not None and len(access_token) > 0, "access_token field is empty"
    
    # Step 2: Call the protected GET /api/v1/users/me endpoint with the token
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    me_response = requests.get(me_url, headers=headers)
    
    # Assertion 4: The GET /api/v1/users/me endpoint is accessible with the obtained token.
    assert me_response.status_code == 200, f"Expected status code 200 for /users/me, but got {me_response.status_code}"
    
    # Parse the /users/me response
    me_data = me_response.json()
    
    # Assertion 5: The GET /api/v1/users/me endpoint returns the user's email.
    assert "email" in me_data, "Response from /users/me does not contain 'email' field"
    assert me_data["email"] == "admin@example.com", f"Expected email to be 'admin@example.com', but got {me_data['email']}"
