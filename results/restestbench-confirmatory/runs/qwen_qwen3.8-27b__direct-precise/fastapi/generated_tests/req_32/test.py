import pytest
import requests
import uuid
import random
import string


def generate_random_email():
    """Generate a random email address."""
    random_string = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    return f"test_{random_string}@example.com"


def test_update_user_email_conflict():
    """
    Test that updating a user's email to an already-registered email returns 409
    with the appropriate error message.
    """
    base_url = "http://localhost:8000"
    
    # Generate unique emails for both users
    email1 = generate_random_email()
    email2 = generate_random_email()
    password = "testpass123"
    
    # Step 1: Register the first user
    register_url = f"{base_url}/api/v1/users/signup"
    register_payload1 = {
        "email": email1,
        "password": password,
        "full_name": "Test User One"
    }
    
    response1 = requests.post(register_url, json=register_payload1)
    assert response1.status_code == 200, f"Failed to register first user: {response1.text}"
    
    # Step 2: Register the second user with a different email
    register_payload2 = {
        "email": email2,
        "password": password,
        "full_name": "Test User Two"
    }
    
    response2 = requests.post(register_url, json=register_payload2)
    assert response2.status_code == 200, f"Failed to register second user: {response2.text}"
    
    # Step 3: Login as the first user to get an access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": email1,
        "password": password
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Failed to login as first user: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Step 4: Attempt to update the first user's email to the second user's email
    update_url = f"{base_url}/api/v1/users/me"
    update_payload = {
        "email": email2
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    update_response = requests.patch(update_url, json=update_payload, headers=headers)
    
    # Verify the response status is 409
    assert update_response.status_code == 409, f"Expected status 409, got {update_response.status_code}: {update_response.text}"
    
    # Verify the response body contains the expected detail message
    response_body = update_response.json()
    assert "detail" in response_body, f"Response body missing 'detail' field: {response_body}"
    assert response_body["detail"] == "User with this email already exists", \
        f"Expected detail 'User with this email already exists', got: {response_body['detail']}"
