import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_register_login_delete_user_and_verify_login_fails():
    # Generate random email and password
    random_id = uuid.uuid4().hex
    email = f"test_{random_id}@example.com"
    password = "Str0ngPass!123"

    # Step 1: Register a new user via the public signup endpoint
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    assert signup_response.status_code == 200, f"Signup failed with status {signup_response.status_code}: {signup_response.text}"

    # Step 2: Authenticate by obtaining an access token using the login access-token endpoint
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 3: Use the returned access token to delete the currently authenticated user
    delete_url = f"{BASE_URL}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    delete_response = requests.delete(delete_url, headers=headers)

    # Assertion 1: Verify the delete response status is 200
    assert delete_response.status_code == 200, f"Delete failed with status {delete_response.status_code}: {delete_response.text}"

    # Assertion 2: Verify the response body JSON contains a field "message" equal to "User deleted successfully"
    delete_body = delete_response.json()
    assert "message" in delete_body, "Response body does not contain 'message' field"
    assert delete_body["message"] == "User deleted successfully", f"Expected message 'User deleted successfully', got '{delete_body['message']}'"

    # Step 4: Verify that login with the deleted user's credentials fails
    login_response_after_delete = requests.post(login_url, data=login_data)
    
    # Assertion 3: Verify that login with the deleted user's credentials fails
    # A failed login typically results in a 400 or 401 status code, not 200
    assert login_response_after_delete.status_code != 200, f"Login with deleted user credentials should fail, but got status {login_response_after_delete.status_code}"
