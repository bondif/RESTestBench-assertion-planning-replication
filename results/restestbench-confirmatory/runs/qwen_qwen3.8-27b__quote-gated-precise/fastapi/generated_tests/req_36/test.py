import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_register_update_and_verify_user():
    # Generate a random email and password
    random_suffix = str(uuid.uuid4())
    email = f"test_{random_suffix}@example.com"
    password = "password123"

    # Step 1: Register a new user
    register_payload = {
        "email": email,
        "password": password,
        "full_name": "Original Name"
    }
    register_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload
    )
    assert register_response.status_code == 200, f"Registration failed: {register_response.text}"
    user_data = register_response.json()
    user_id = user_data["id"]

    # Step 2: Authenticate as superuser to obtain an access token
    login_payload = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]

    # Step 3: Update the registered user by id to set full_name to "Updated_full_name"
    update_payload = {
        "full_name": "Updated_full_name"
    }
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    update_response = requests.patch(
        f"{BASE_URL}/api/v1/users/{user_id}",
        json=update_payload,
        headers=headers
    )

    # Assertion 1: Verify the update response status is 200
    assert update_response.status_code == 200, f"Update failed with status {update_response.status_code}: {update_response.text}"

    # Assertion 2: Verify the response body contains full_name equal to "Updated_full_name"
    update_body = update_response.json()
    assert update_body.get("full_name") == "Updated_full_name", f"Expected full_name 'Updated_full_name', got {update_body.get('full_name')}"

    # Step 4: Re-fetch the user by id to verify the update persisted
    fetch_response = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers
    )
    assert fetch_response.status_code == 200, f"Fetch failed with status {fetch_response.status_code}: {fetch_response.text}"
    fetch_body = fetch_response.json()

    # Assertion 3: Verify the update persisted when re-fetching the user by id
    assert fetch_body.get("full_name") == "Updated_full_name", f"Update did not persist. Expected full_name 'Updated_full_name', got {fetch_body.get('full_name')}"
