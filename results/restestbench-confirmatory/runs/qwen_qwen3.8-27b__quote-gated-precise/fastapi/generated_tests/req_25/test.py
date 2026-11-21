import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_retrieve_user_by_random_uuid_returns_403():
    # Step 1: Register a new normal user
    email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    password = "Str0ngPass123!"
    full_name = "Test User"

    register_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }

    register_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload
    )
    
    # Structural precondition: registration should succeed to proceed
    assert register_response.status_code == 200, f"Registration failed: {register_response.text}"

    # Step 2: Obtain an access token via the authentication endpoint
    login_payload = {
        "username": email,
        "password": password
    }

    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload
    )
    
    # Structural precondition: login should succeed to proceed
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 3: Attempt to retrieve a user by ID using a random UUID that is not the authenticated user's ID
    random_user_id = str(uuid.uuid4())
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    get_user_response = requests.get(
        f"{BASE_URL}/api/v1/users/{random_user_id}",
        headers=headers
    )

    # Planned Assertions
    # 1. Verify the response status is 403
    assert get_user_response.status_code == 403, f"Expected status code 403, but got {get_user_response.status_code}"
    
    # 2. Verify the response body equals {"detail": "The user doesn't have enough privileges"}
    expected_body = {"detail": "The user doesn't have enough privileges"}
    assert get_user_response.json() == expected_body, f"Expected body {expected_body}, but got {get_user_response.json()}"
