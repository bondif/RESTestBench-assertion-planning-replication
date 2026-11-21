import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_register_and_retrieve_user():
    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Register a new normal user
    register_url = f"{BASE_URL}/api/v1/users/signup"
    new_email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    register_payload = {
        "email": new_email,
        "password": "password123",
        "full_name": "Test User"
    }
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    created_user = register_response.json()
    created_user_id = created_user["id"]
    created_user_email = created_user["email"]

    # Step 3: Retrieve the registered user by its ID using the superuser access token
    retrieve_url = f"{BASE_URL}/api/v1/users/{created_user_id}"
    retrieve_response = requests.get(retrieve_url, headers=headers)

    # Assertions based on planned_assertions
    # 1. Verify the HTTP response status is a success (status code in the 200-299 range)
    assert 200 <= retrieve_response.status_code <= 299, f"Expected status code in 200-299 range, got {retrieve_response.status_code}"

    # 2. Verify the response body contains an 'email' field equal to the email of the user that was created
    response_body = retrieve_response.json()
    assert "email" in response_body, "Response body does not contain 'email' field"
    assert response_body["email"] == created_user_email, f"Email mismatch: expected {created_user_email}, got {response_body['email']}"

    # 3. Verify the response body contains an 'id' field that matches the created user's id
    assert "id" in response_body, "Response body does not contain 'id' field"
    assert response_body["id"] == created_user_id, f"ID mismatch: expected {created_user_id}, got {response_body['id']}"

    # 4. Verify the response body contains an 'is_active' field that is true
    assert "is_active" in response_body, "Response body does not contain 'is_active' field"
    assert response_body["is_active"] is True, f"Expected 'is_active' to be True, got {response_body['is_active']}"
