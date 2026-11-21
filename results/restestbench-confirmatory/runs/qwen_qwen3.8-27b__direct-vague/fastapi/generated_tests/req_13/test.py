import pytest
import requests


def test_login_rejects_wrong_password():
    """
    Test that the login endpoint rejects a wrong password.
    
    This test verifies that when a user attempts to log in with a correct username
    but an incorrect password, the API returns an error response (not a successful
    token response).
    """
    base_url = "http://localhost:8000"
    login_url = f"{base_url}/api/v1/login/access-token"
    
    # Use a known test user (typically created during setup) with a wrong password
    # The standard test user in this project is admin@example.com with password 123456
    # We'll use the correct username but a deliberately wrong password
    wrong_password_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "wrongpassword123",  # Deliberately wrong password
        "scope": "",
        "client_id": "",
        "client_secret": ""
    }
    
    response = requests.post(
        login_url,
        data=wrong_password_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    # The API should reject the login with a 401 Unauthorized status
    # (or potentially 400 Bad Request, but 401 is the standard for authentication failures)
    assert response.status_code == 401, (
        f"Expected status code 401 for wrong password, but got {response.status_code}. "
        f"Response body: {response.text}"
    )
    
    # Verify the response does NOT contain an access token
    try:
        response_json = response.json()
        # If it's a JSON response, ensure there's no access_token field
        if isinstance(response_json, dict):
            assert "access_token" not in response_json, (
                "Response should not contain an access_token when password is wrong"
            )
    except ValueError:
        # If response is not JSON, that's acceptable for error responses
        pass
