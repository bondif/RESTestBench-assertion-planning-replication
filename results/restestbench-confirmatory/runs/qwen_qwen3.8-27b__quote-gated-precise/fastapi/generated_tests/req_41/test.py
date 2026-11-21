import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_register_delete_user_flow():
    # Generate random email and password
    random_suffix = str(uuid.uuid4())
    email = f"test_{random_suffix}@example.com"
    password = "password123"

    # Step 1: Register a new user
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    register_response = requests.post(register_url, json=register_payload)
    
    # Assert registration response contains the created user's id
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    register_data = register_response.json()
    assert "id" in register_data, "Registration response does not contain 'id' field"
    user_id = register_data["id"]

    # Step 2: Authenticate as superuser to obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assert superuser authentication yields an access token
    assert login_response.status_code == 200, f"Superuser login failed with status {login_response.status_code}: {login_response.text}"
    login_data_response = login_response.json()
    assert "access_token" in login_data_response, "Login response does not contain 'access_token' field"
    access_token = login_data_response["access_token"]

    # Step 3: Delete the previously registered user using superuser credentials
    delete_url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    delete_response = requests.delete(delete_url, headers=headers)
    
    # Assert delete operation response status is 200
    assert delete_response.status_code == 200, f"Delete operation failed with status {delete_response.status_code}: {delete_response.text}"
    
    # Assert delete operation response body contains message field with specific value
    delete_data = delete_response.json()
    assert "message" in delete_data, "Delete response does not contain 'message' field"
    assert delete_data["message"] == "User deleted successfully", f"Expected message 'User deleted successfully', got '{delete_data['message']}'"

    # Step 4: Verify user was actually deleted by attempting to login as the deleted user
    deleted_user_login_data = {
        "username": email,
        "password": password
    }
    deleted_user_login_response = requests.post(login_url, data=deleted_user_login_data)
    
    # Assert attempting to login as the deleted user fails with 400 status code
    assert deleted_user_login_response.status_code == 400, f"Expected login for deleted user to fail with 400, got {deleted_user_login_response.status_code}"
