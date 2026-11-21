import pytest
import requests
import uuid
import random
import string


def generate_random_email():
    """Generate a random email address."""
    random_string = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    return f"test_{random_string}@example.com"


def generate_random_password():
    """Generate a random password that meets the minimum length requirement."""
    # Password must be at least 8 characters and at most 40
    password = ''.join(random.choices(string.ascii_letters + string.digits, k=16))
    return password


def test_register_login_delete_user_flow():
    """
    Test the complete flow:
    1. Register a new user via the public signup endpoint
    2. Authenticate by obtaining an access token using the login endpoint
    3. Use the access token to delete the currently authenticated user
    4. Verify the delete response status is 200
    5. Verify the response body contains "message" equal to "User deleted successfully"
    6. Verify that login with the deleted user's credentials fails
    """
    base_url = "http://localhost:8000"
    
    # Generate random credentials
    email = generate_random_email()
    password = generate_random_password()
    full_name = "Test User"
    
    # Step 1: Register a new user via the public signup endpoint
    signup_url = f"{base_url}/api/v1/users/signup"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    
    signup_response = requests.post(signup_url, json=signup_payload)
    
    # Verify signup was successful
    assert signup_response.status_code == 200, f"Signup failed with status {signup_response.status_code}: {signup_response.text}"
    
    # Verify the response structure
    signup_data = signup_response.json()
    assert "email" in signup_data, "Response does not contain 'email' field"
    assert "id" in signup_data, "Response does not contain 'id' field"
    assert signup_data["email"] == email, f"Email mismatch: expected {email}, got {signup_data['email']}"
    
    # Step 2: Authenticate by obtaining an access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    # Verify the response structure
    login_data_response = login_response.json()
    assert "access_token" in login_data_response, "Response does not contain 'access_token' field"
    assert "token_type" in login_data_response, "Response does not contain 'token_type' field"
    
    access_token = login_data_response["access_token"]
    assert access_token, "Access token is empty"
    
    # Step 3: Use the access token to delete the currently authenticated user
    delete_url = f"{base_url}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    delete_response = requests.delete(delete_url, headers=headers)
    
    # Step 4: Verify the delete response status is 200
    assert delete_response.status_code == 200, f"Delete failed with status {delete_response.status_code}: {delete_response.text}"
    
    # Step 5: Verify the response body JSON contains a field "message" equal to "User deleted successfully"
    delete_data = delete_response.json()
    assert "message" in delete_data, "Response does not contain 'message' field"
    assert delete_data["message"] == "User deleted successfully", f"Message mismatch: expected 'User deleted successfully', got '{delete_data['message']}'"
    
    # Step 6: Verify that login with the deleted user's credentials fails
    login_response_after_delete = requests.post(login_url, data=login_data)
    
    # The login should fail because the user has been deleted
    # Typically this would return a 401 or 400 status code
    assert login_response_after_delete.status_code != 200, f"Login should fail after user deletion, but got status {login_response_after_delete.status_code}"
    
    # More specifically, it should be a 401 Unauthorized or 400 Bad Request
    assert login_response_after_delete.status_code in [400, 401, 422], f"Expected login to fail with 400, 401, or 422, but got {login_response_after_delete.status_code}"
