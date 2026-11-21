import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_private_user_creation_and_retrieval():
    # Step 1: Create a new user using the private user creation operation
    create_user_payload = {
        "email": "pollo@listo.com",
        "password": "password123",
        "full_name": "Pollo Listo"
    }
    create_user_response = requests.post(
        f"{BASE_URL}/api/v1/private/users/",
        json=create_user_payload
    )
    
    # Assert response status is 200
    assert create_user_response.status_code == 200
    
    # Parse response JSON and extract the returned 'id'
    create_user_data = create_user_response.json()
    assert create_user_data.get("id") is not None
    user_id = create_user_data["id"]
    
    # Step 2: Authenticate as the superuser via the login access token operation
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    
    # Assert login response status is 200
    assert login_response.status_code == 200
    
    # Parse login response JSON and extract access token
    login_data_json = login_response.json()
    assert login_data_json.get("access_token") is not None
    access_token = login_data_json["access_token"]
    
    # Step 3: Use the access token to retrieve the created user by id
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    retrieve_user_response = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers
    )
    
    # Assert retrieval response status is 200
    assert retrieve_user_response.status_code == 200
    
    # Parse retrieval response JSON
    retrieved_user_data = retrieve_user_response.json()
    
    # Assert the retrieved user's 'email' is 'pollo@listo.com'
    assert retrieved_user_data.get("email") == "pollo@listo.com"
    
    # Assert the retrieved user's 'full_name' is 'Pollo Listo'
    assert retrieved_user_data.get("full_name") == "Pollo Listo"
