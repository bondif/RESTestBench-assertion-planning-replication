import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_test_token_endpoint_returns_user_email():
    # Step 1: Get an access token by logging in
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "admin12345"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 2: Use the access token to call the test-token endpoint
    test_token_url = f"{BASE_URL}/api/v1/login/test-token"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    test_token_response = requests.post(test_token_url, headers=headers)
    
    # Assertion 1: The POST /api/v1/login/test-token endpoint returns a 200 status code
    assert test_token_response.status_code == 200, f"Test token endpoint failed with status {test_token_response.status_code}"

    # Assertion 2: The response body contains an 'email' field
    response_body = test_token_response.json()
    assert "email" in response_body, "Response body does not contain 'email' field"

    # Assertion 3: The 'email' field matches the email address of the authenticated user
    # Since we logged in with admin@example.com, the email should match
    assert response_body["email"] == "admin@example.com", f"Email mismatch: expected 'admin@example.com', got '{response_body['email']}'"
