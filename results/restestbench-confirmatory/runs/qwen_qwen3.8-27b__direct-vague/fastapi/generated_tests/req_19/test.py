import pytest
import requests


def test_create_private_user_and_retrieve_by_id():
    base_url = "http://localhost:8000"
    
    # Step 1: Login as superuser to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Step 2: Create a private user
    create_user_url = f"{base_url}/api/v1/private/users/"
    user_data = {
        "email": "pollo@listo.com",
        "password": "password123",
        "full_name": "Pollo Listo"
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    create_response = requests.post(create_user_url, json=user_data, headers=headers)
    assert create_response.status_code == 200, f"User creation failed with status {create_response.status_code}: {create_response.text}"
    
    created_user = create_response.json()
    assert "id" in created_user, "User ID not found in creation response"
    assert "email" in created_user, "Email not found in creation response"
    
    user_id = created_user["id"]
    
    # Step 3: Retrieve the user by ID
    get_user_url = f"{base_url}/api/v1/users/{user_id}"
    get_response = requests.get(get_user_url, headers=headers)
    assert get_response.status_code == 200, f"Failed to retrieve user by ID with status {get_response.status_code}: {get_response.text}"
    
    retrieved_user = get_response.json()
    
    # Step 4: Check the values
    assert retrieved_user["id"] == user_id, f"User ID mismatch: expected {user_id}, got {retrieved_user['id']}"
    assert retrieved_user["email"] == "pollo@listo.com", f"Email mismatch: expected 'pollo@listo.com', got {retrieved_user['email']}"
    assert retrieved_user["full_name"] == "Pollo Listo", f"Full name mismatch: expected 'Pollo Listo', got {retrieved_user['full_name']}"
    assert retrieved_user["is_active"] == True, f"User should be active, got {retrieved_user['is_active']}"
    assert retrieved_user["is_superuser"] == False, f"User should not be superuser, got {retrieved_user['is_superuser']}"
