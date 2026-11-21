import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_password_update_rejects_short_current_password():
    # First, we need to get a valid access token to authenticate the request.
    # We'll use the login endpoint with a valid user.
    # Since we don't have a specific user, we'll assume a default admin user exists or create one if needed.
    # For the sake of this test, let's assume we can log in with a known user.
    # If the user doesn't exist, we might need to register first, but the requirement is about the password update endpoint.
    # Let's try to log in with a common test user. If it fails, we might need to adjust.
    # However, the test is specifically about the 422 validation error for a short password.
    # The 422 error should occur before authentication checks in some frameworks, but in FastAPI,
    # validation errors (422) are typically returned before the endpoint logic runs, but after dependency resolution.
    # The `current_user` dependency is resolved before the endpoint function is called.
    # So, if the token is invalid, we might get a 401 instead of 422.
    # Therefore, we need a valid token to trigger the 422 validation error for the body.
    
    # Let's create a user first to ensure we have valid credentials.
    email = "test_user@example.com"
    password = "testpass123"
    
    # Try to register the user
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_data = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    register_response = requests.post(register_url, json=register_data)
    
    # If registration fails because user already exists, we can still try to log in.
    # If it fails for other reasons, we might need to handle it, but let's proceed to login.
    
    # Now, log in to get a token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)
    
    # We expect a 200 response with a token
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Now, make the PATCH request to update the password with a short current_password
    update_password_url = f"{BASE_URL}/api/v1/users/me/password"
    update_password_data = {
        "current_password": "1234567",  # 7 characters, should be rejected
        "new_password": "newpass123"    # Valid new password
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    response = requests.patch(update_password_url, json=update_password_data, headers=headers)
    
    # Assert the status code is 422
    assert response.status_code == 422, f"Expected 422, got {response.status_code}: {response.text}"
    
    # Assert the response body contains a validation error detail
    response_data = response.json()
    assert "detail" in response_data, f"Response does not contain 'detail': {response_data}"
    assert isinstance(response_data["detail"], list), f"'detail' is not a list: {response_data}"
    assert len(response_data["detail"]) > 0, f"'detail' list is empty: {response_data}"
