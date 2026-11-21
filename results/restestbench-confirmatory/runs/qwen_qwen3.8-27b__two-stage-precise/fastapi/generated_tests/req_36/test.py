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
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": "Original Name"
    }
    register_response = requests.post(register_url, json=register_payload)
    
    # Assertion 1: Registration returns 200
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    # Assertion 2: Response body contains a valid user object with an 'id' field
    user_data = register_response.json()
    assert "id" in user_data, f"Registration response missing 'id' field: {user_data}"
    user_id = user_data["id"]

    # Step 2: Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assertion 3: Authentication returns 200
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    # Assertion 4: Response body contains an 'access_token' field
    token_data = login_response.json()
    assert "access_token" in token_data, f"Login response missing 'access_token' field: {token_data}"
    access_token = token_data["access_token"]
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    # Step 3: Update the registered user
    update_url = f"{BASE_URL}/api/v1/users/{user_id}"
    update_payload = {
        "full_name": "Updated_full_name"
    }
    update_response = requests.patch(update_url, json=update_payload, headers=headers)
    
    # Assertion 5: Update returns 200
    assert update_response.status_code == 200, f"Update failed with status {update_response.status_code}: {update_response.text}"
    
    # Assertion 6: Update response body contains 'full_name' equal to 'Updated_full_name'
    updated_user_data = update_response.json()
    assert updated_user_data.get("full_name") == "Updated_full_name", f"Update response full_name is not 'Updated_full_name': {updated_user_data}"

    # Step 4: Re-fetch the user to verify persistence
    fetch_url = f"{BASE_URL}/api/v1/users/{user_id}"
    fetch_response = requests.get(fetch_url, headers=headers)
    
    # Assertion 7: Re-fetch returns 200
    assert fetch_response.status_code == 200, f"Fetch failed with status {fetch_response.status_code}: {fetch_response.text}"
    
    # Assertion 8: Re-fetched user response body contains 'full_name' equal to 'Updated_full_name'
    fetched_user_data = fetch_response.json()
    assert fetched_user_data.get("full_name") == "Updated_full_name", f"Fetched user full_name is not 'Updated_full_name': {fetched_user_data}"
