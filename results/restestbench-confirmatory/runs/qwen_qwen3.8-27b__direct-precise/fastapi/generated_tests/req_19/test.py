import pytest
import requests


def test_create_and_retrieve_user():
    base_url = "http://localhost:8000"
    
    # Step 1: Create a new user using the private user creation operation
    create_user_url = f"{base_url}/api/v1/private/users/"
    create_user_payload = {
        "email": "pollo@listo.com",
        "password": "password123",
        "full_name": "Pollo Listo"
    }
    
    create_response = requests.post(create_user_url, json=create_user_payload)
    
    # Verify the response status is 200
    assert create_response.status_code == 200, f"Expected status 200, got {create_response.status_code}"
    
    # Parse the response JSON and extract the returned 'id'
    create_data = create_response.json()
    assert "id" in create_data, "Response does not contain 'id' field"
    user_id = create_data["id"]
    assert user_id is not None, "User ID is None"
    
    # Step 2: Authenticate as the superuser to obtain an access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login response
    assert login_response.status_code == 200, f"Expected login status 200, got {login_response.status_code}"
    
    login_data_response = login_response.json()
    assert "access_token" in login_data_response, "Login response does not contain 'access_token'"
    access_token = login_data_response["access_token"]
    assert access_token is not None, "Access token is None"
    
    # Step 3: Use the access token to retrieve the created user by id
    read_user_url = f"{base_url}/api/v1/users/{user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    read_response = requests.get(read_user_url, headers=headers)
    
    # Verify the retrieval response status is 200
    assert read_response.status_code == 200, f"Expected read status 200, got {read_response.status_code}"
    
    # Parse the response JSON
    read_data = read_response.json()
    
    # Verify the retrieved user's 'email' is 'pollo@listo.com'
    assert "email" in read_data, "Retrieved user does not contain 'email' field"
    assert read_data["email"] == "pollo@listo.com", f"Expected email 'pollo@listo.com', got '{read_data['email']}'"
    
    # Verify the retrieved user's 'full_name' is 'Pollo Listo'
    assert "full_name" in read_data, "Retrieved user does not contain 'full_name' field"
    assert read_data["full_name"] == "Pollo Listo", f"Expected full_name 'Pollo Listo', got '{read_data['full_name']}'"
