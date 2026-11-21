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

    # Assert registration status
    assert register_response.status_code == 200, f"Expected 200, got {register_response.status_code}"

    # Assert response body contains 'id' with valid UUID
    register_data = register_response.json()
    assert "id" in register_data, "Response body does not contain 'id'"
    user_id = register_data["id"]
    try:
        uuid.UUID(user_id)
    except ValueError:
        pytest.fail(f"Invalid UUID format: {user_id}")

    # Step 2: Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    superuser_credentials = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=superuser_credentials)

    # Assert login status
    assert login_response.status_code == 200, f"Expected 200, got {login_response.status_code}"

    # Assert response body contains 'access_token' with non-empty string
    login_data = login_response.json()
    assert "access_token" in login_data, "Response body does not contain 'access_token'"
    access_token = login_data["access_token"]
    assert isinstance(access_token, str) and len(access_token) > 0, "access_token is not a non-empty string"

    # Step 3: Delete the previously registered user using superuser token
    delete_url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    delete_response = requests.delete(delete_url, headers=headers)

    # Assert delete status
    assert delete_response.status_code == 200, f"Expected 200, got {delete_response.status_code}"

    # Assert delete response body contains 'message' with specific value
    delete_data = delete_response.json()
    assert "message" in delete_data, "Response body does not contain 'message'"
    assert delete_data["message"] == "User deleted successfully", f"Expected 'User deleted successfully', got '{delete_data['message']}'"

    # Step 4: Verify user was deleted by attempting to login as the deleted user
    deleted_user_credentials = {
        "username": email,
        "password": password
    }
    deleted_login_response = requests.post(login_url, data=deleted_user_credentials)

    # Assert login attempt for deleted user fails with 400
    assert deleted_login_response.status_code == 400, f"Expected 400, got {deleted_login_response.status_code}"
