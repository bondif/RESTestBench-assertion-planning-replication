import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_register_and_retrieve_user():
    # Step 1: Authenticate as superuser to obtain an access token
    login_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    access_token = login_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Register a new normal user
    new_email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    register_payload = {
        "email": new_email,
        "password": "password123",
        "full_name": "Test User",
    }
    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload,
    )
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"
    created_user = register_resp.json()
    created_user_id = created_user["id"]
    created_user_email = created_user["email"]

    # Step 3: Retrieve the registered user by ID using the superuser access token
    retrieve_resp = requests.get(
        f"{BASE_URL}/api/v1/users/{created_user_id}",
        headers=auth_headers,
    )

    # Planned assertions
    # 1. The HTTP response status code for retrieving the registered user by ID using the superuser access token is in the 200-299 range.
    assert 200 <= retrieve_resp.status_code <= 299, f"Expected 2xx status, got {retrieve_resp.status_code}: {retrieve_resp.text}"

    body = retrieve_resp.json()

    # 2. The response body contains an 'email' field equal to the email of the user that was created.
    assert body["email"] == created_user_email, f"Email mismatch: expected {created_user_email}, got {body['email']}"

    # 3. The response body contains an 'id' field that matches the created user's id.
    assert body["id"] == created_user_id, f"ID mismatch: expected {created_user_id}, got {body['id']}"

    # 4. The response body contains an 'is_active' field that is true.
    assert body["is_active"] is True, f"Expected is_active to be True, got {body['is_active']}"
