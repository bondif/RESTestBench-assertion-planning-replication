import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_create_private_user_and_retrieve_by_id():
    # Step 1: Create a private user
    create_user_payload = {
        "email": "pollo@listo.com",
        "password": "password123",
        "full_name": "Pollo Listo"
    }
    create_response = requests.post(
        f"{BASE_URL}/api/v1/private/users/",
        json=create_user_payload
    )
    assert create_response.status_code == 200, f"Failed to create user: {create_response.text}"
    created_user = create_response.json()
    user_id = created_user["id"]

    # Step 2: Login as superuser to get access token
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200, f"Failed to login: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]

    # Step 3: Retrieve the created user by ID using the superuser token
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    retrieve_response = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers
    )
    assert retrieve_response.status_code == 200, f"Failed to retrieve user: {retrieve_response.text}"
    retrieved_user = retrieve_response.json()

    # Step 4: Assert the retrieved user's email and full name
    assert retrieved_user["email"] == "pollo@listo.com", f"Email mismatch: {retrieved_user['email']}"
    assert retrieved_user["full_name"] == "Pollo Listo", f"Full name mismatch: {retrieved_user['full_name']}"
