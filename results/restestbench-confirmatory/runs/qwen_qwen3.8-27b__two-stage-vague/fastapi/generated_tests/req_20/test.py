import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_retrieves_own_profile():
    # Step 1: Login as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assertion 1: Login returns 200
    assert login_response.status_code == 200, f"Expected 200, got {login_response.status_code}"
    
    # Assertion 2: Login response contains a valid access token
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    assert access_token, "Access token is empty"
    
    # Step 2: Retrieve own profile
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    me_response = requests.get(me_url, headers=headers)
    
    # Assertion 3: GET /api/v1/users/me returns 200
    assert me_response.status_code == 200, f"Expected 200, got {me_response.status_code}"
    
    profile = me_response.json()
    
    # Assertion 4: Returned profile's email is 'admin@example.com'
    assert profile.get("email") == "admin@example.com", f"Expected email 'admin@example.com', got {profile.get('email')}"
    
    # Assertion 5: Returned profile's is_superuser field is true
    assert profile.get("is_superuser") is True, f"Expected is_superuser to be True, got {profile.get('is_superuser')}"
    
    # Assertion 6: Returned profile's is_active field is true
    assert profile.get("is_active") is True, f"Expected is_active to be True, got {profile.get('is_active')}"
