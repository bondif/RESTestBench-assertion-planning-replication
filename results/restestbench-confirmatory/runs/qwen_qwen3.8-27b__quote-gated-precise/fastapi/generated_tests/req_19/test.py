import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_create_and_retrieve_user():
    # Step 1: Create a new user using the private user creation operation
    create_payload = {
        "email": "pollo@listo.com",
        "password": "password123",
        "full_name": "Pollo Listo"
    }
    create_response = requests.post(
        f"{BASE_URL}/api/v1/private/users/",
        json=create_payload
    )
    
    # Assertion 1: Verify the response status is 200
    assert create_response.status_code == 200, f"Expected status 200, got {create_response.status_code}"
    
    # Assertion 2: Parse the response JSON and extract the returned 'id'
    create_data = create_response.json()
    assert "id" in create_data, "Response JSON does not contain 'id' field"
    user_id = create_data["id"]
    
    # Step 2: Authenticate as the superuser to obtain an access token
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    login_data_response = login_response.json()
    access_token = login_data_response["access_token"]
    
    # Step 3: Use the access token to retrieve the created user by id
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    retrieve_response = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers
    )
    
    # Assertion 3: Verify the retrieval response status is 200
    assert retrieve_response.status_code == 200, f"Expected status 200, got {retrieve_response.status_code}"
    
    # Step 4: Verify the retrieved user's fields
    retrieved_user = retrieve_response.json()
    
    # Assertion 4: Verify the retrieved user's 'email' is 'pollo@listo.com'
    assert retrieved_user["email"] == "pollo@listo.com", f"Expected email 'pollo@listo.com', got {retrieved_user['email']}"
    
    # Assertion 5: Verify the retrieved user's 'full_name' is 'Pollo Listo'
    assert retrieved_user["full_name"] == "Pollo Listo", f"Expected full_name 'Pollo Listo', got {retrieved_user['full_name']}"
