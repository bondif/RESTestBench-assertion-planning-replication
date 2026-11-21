import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_create_private_user_and_retrieve_by_id():
    # Step 1: Create a private user
    create_url = f"{BASE_URL}/api/v1/private/users/"
    payload = {
        "email": "pollo@listo.com",
        "password": "password123",
        "full_name": "Pollo Listo"
    }
    response = requests.post(create_url, json=payload)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    
    user_data = response.json()
    assert "id" in user_data, "Response does not contain 'id'"
    assert user_data.get("email") == "pollo@listo.com", f"Expected email 'pollo@listo.com', got {user_data.get('email')}"
    assert user_data.get("full_name") == "Pollo Listo", f"Expected full_name 'Pollo Listo', got {user_data.get('full_name')}"
    
    user_id = user_data["id"]

    # Step 2: Retrieve the user by ID
    # First, we need a token to access the protected endpoint /api/v1/users/{user_id}
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token, "No access token in login response"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    retrieve_url = f"{BASE_URL}/api/v1/users/{user_id}"
    retrieve_response = requests.get(retrieve_url, headers=headers)
    assert retrieve_response.status_code == 200, f"Expected 200, got {retrieve_response.status_code}: {retrieve_response.text}"
    
    retrieved_user = retrieve_response.json()
    
    # Step 3: Check the values
    assert retrieved_user.get("email") == "pollo@listo.com", f"Expected email 'pollo@listo.com', got {retrieved_user.get('email')}"
    assert retrieved_user.get("full_name") == "Pollo Listo", f"Expected full_name 'Pollo Listo', got {retrieved_user.get('full_name')}"
