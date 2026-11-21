import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_register_user_and_retrieve_other_user_by_id():
    # Generate unique email and password for the new user
    unique_id = uuid.uuid4().hex
    email = f"test_{unique_id}@example.com"
    password = "Str0ngPass123!"
    full_name = "Test User"

    # Step 1: Register a new normal user
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200

    # Step 2: Obtain an access token via the authentication endpoint
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200
    login_data_response = login_response.json()
    assert "access_token" in login_data_response
    access_token = login_data_response["access_token"]
    assert access_token is not None and len(access_token) > 0

    # Step 3: Attempt to retrieve a user by ID using a random UUID that is not the authenticated user's ID
    random_user_id = str(uuid.uuid4())
    retrieve_url = f"{BASE_URL}/api/v1/users/{random_user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    retrieve_response = requests.get(retrieve_url, headers=headers)
    
    # Verify the response status is 403
    assert retrieve_response.status_code == 403
    
    # Verify the response body equals {"detail": "The user doesn't have enough privileges"}
    assert retrieve_response.json() == {"detail": "The user doesn't have enough privileges"}
