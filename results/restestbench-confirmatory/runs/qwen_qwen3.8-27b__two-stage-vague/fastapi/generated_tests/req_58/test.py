import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_update_user_me_rejects_invalid_email_format():
    # First, we need to get a valid access token to authenticate the request.
    # We'll use the login endpoint with dummy credentials.
    # Note: In a real scenario, you would use valid credentials.
    # For this test, we assume that the server allows login with any valid format credentials
    # or we can use a pre-existing user. However, since we don't have valid credentials,
    # we might need to register a user first or use a known test user.
    # Let's try to register a user first to get a valid token.
    
    # Register a new user
    register_data = {
        "email": "testuser@example.com",
        "password": "testpassword123",
        "full_name": "Test User"
    }
    register_response = requests.post(f"{BASE_URL}/api/v1/users/signup", json=register_data)
    
    # If registration fails (e.g., user already exists), try to login
    if register_response.status_code != 200:
        login_data = {
            "username": "testuser@example.com",
            "password": "testpassword123"
        }
        login_response = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=login_data)
        assert login_response.status_code == 200, f"Failed to login: {login_response.text}"
        token = login_response.json()["access_token"]
    else:
        # If registration succeeded, we need to login to get the token
        login_data = {
            "username": "testuser@example.com",
            "password": "testpassword123"
        }
        login_response = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=login_data)
        assert login_response.status_code == 200, f"Failed to login after registration: {login_response.text}"
        token = login_response.json()["access_token"]
    
    # Now, make the PATCH request with an invalid email format
    update_data = {
        "email": "invalid@"
    }
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    response = requests.patch(f"{BASE_URL}/api/v1/users/me", json=update_data, headers=headers)
    
    # Assertions based on planned_assertions
    assert response.status_code == 422, f"Expected 422 status code, got {response.status_code}"
    
    response_body = response.json()
    assert "detail" in response_body, "Response body should contain a 'detail' field"
    assert isinstance(response_body["detail"], list), "'detail' field should be a list"
    assert len(response_body["detail"]) > 0, "'detail' field should not be empty"
