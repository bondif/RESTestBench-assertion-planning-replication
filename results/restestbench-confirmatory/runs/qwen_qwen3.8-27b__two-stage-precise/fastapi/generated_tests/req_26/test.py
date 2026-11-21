import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_duplicate_user_creation_returns_400_without_id():
    # Step 1: Authenticate as superuser to obtain an access token
    login_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Generate a unique email and password for the new user
    unique_id = uuid.uuid4().hex
    email = f"test_{unique_id}@example.com"
    password = "password123"

    user_payload = {
        "email": email,
        "password": password,
    }

    # Step 3: Create the first user
    create_response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=user_payload,
        headers=headers,
    )
    assert create_response.status_code == 200, f"First user creation failed: {create_response.text}"

    # Step 4: Attempt to create a duplicate user with the same email and password
    duplicate_response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=user_payload,
        headers=headers,
    )

    # Assertions based on planned_assertions
    # 1. Verify the response status for the duplicate-creation attempt is 400.
    assert duplicate_response.status_code == 400, (
        f"Expected status code 400 for duplicate user creation, "
        f"but got {duplicate_response.status_code}: {duplicate_response.text}"
    )

    # 2. Verify the response body of the duplicate-creation attempt does not contain the '_id' field.
    try:
        response_body = duplicate_response.json()
    except ValueError:
        # If the body is not valid JSON, it certainly doesn't contain a '_id' field in a JSON structure
        response_body = {}

    assert "_id" not in response_body, (
        f"Response body for duplicate user creation should not contain '_id' field, "
        f"but found: {response_body}"
    )
