import requests
import pytest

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
    
    # Assertion 1: POST /api/v1/login/access-token returns status code 200
    assert login_response.status_code == 200, f"Expected status code 200, got {login_response.status_code}"
    
    login_json = login_response.json()
    
    # Assertion 2: The 'token_type' field in the login response equals 'bearer'
    assert login_json.get("token_type") == "bearer", f"Expected token_type 'bearer', got {login_json.get('token_type')}"
    
    # Assertion 3: The 'access_token' field in the login response is not empty
    access_token = login_json.get("access_token")
    assert access_token is not None and access_token != "", "access_token field is empty or missing"
    
    # Step 2: Call the protected GET /api/v1/users/me endpoint with the token
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    me_response = requests.get(me_url, headers=headers)
    
    # Assertion 4: GET /api/v1/users/me with the obtained access token returns status code 200
    assert me_response.status_code == 200, f"Expected status code 200, got {me_response.status_code}"
    
    me_json = me_response.json()
    
    # Assertion 5: The 'email' field in the GET /api/v1/users/me response equals 'admin@example.com'
    assert me_json.get("email") == "admin@example.com", f"Expected email 'admin@example.com', got {me_json.get('email')}"
