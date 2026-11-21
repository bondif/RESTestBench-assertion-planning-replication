import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_register_and_login():
    # Step 1: Register a new user
    register_payload = {
        "email": "testuser@example.com",
        "password": "SecureP@ss123"
    }
    register_response = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload
    )
    
    # Assert registration returns 200
    assert register_response.status_code == 200, f"Expected 200, got {register_response.status_code}"
    
    # Step 2: Login with the same credentials
    login_payload = {
        "email": "testuser@example.com",
        "password": "SecureP@ss123"
    }
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload
    )
    
    # Assert login returns 200 and contains a token
    assert login_response.status_code == 200, f"Expected 200, got {login_response.status_code}"
    
    # Verify a token is returned
    try:
        login_data = login_response.json()
    except ValueError:
        pytest.fail("Login response is not valid JSON")
    
    # Check that a token is present in the response
    # Based on the schema, the token could be in 'accessToken' or similar
    # The requirement says "verify a token is returned"
    # Looking at the schema: AccessTokenResponse has 'accessToken'
    assert "accessToken" in login_data, "No 'accessToken' found in login response"
    assert login_data["accessToken"], "accessToken is empty"
