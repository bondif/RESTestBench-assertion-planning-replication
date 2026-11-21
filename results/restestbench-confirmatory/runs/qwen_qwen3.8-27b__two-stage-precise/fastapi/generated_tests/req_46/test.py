import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_signup_create_item_delete_user_item_not_found():
    # Generate a unique email for the new user
    unique_id = str(uuid.uuid4())
    email = f"test_{unique_id}@example.com"
    password = "password123"
    full_name = "Test User"

    # 1. Register a new user via signup
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    assert signup_response.status_code == 200

    # 2. Authenticate to get a token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200
    login_data_response = login_response.json()
    assert "access_token" in login_data_response
    user_token = login_data_response["access_token"]
    user_headers = {"Authorization": f"Bearer {user_token}"}

    # 3. Create an item using that token
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {
        "title": "Test Item",
        "description": "A test item"
    }
    create_item_response = requests.post(create_item_url, json=item_payload, headers=user_headers)
    assert create_item_response.status_code == 200
    item_data = create_item_response.json()
    assert "id" in item_data
    item_id = item_data["id"]

    # 4. Delete the user's own account via DELETE /api/v1/users/me
    delete_user_url = f"{BASE_URL}/api/v1/users/me"
    delete_user_response = requests.delete(delete_user_url, headers=user_headers)
    assert delete_user_response.status_code == 200
    delete_user_data = delete_user_response.json()
    assert delete_user_data.get("message") == "User deleted successfully"

    # 5. Login as superuser (admin@example.com / password123)
    superuser_login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    superuser_login_response = requests.post(login_url, data=superuser_login_data)
    assert superuser_login_response.status_code == 200
    superuser_login_data_response = superuser_login_response.json()
    assert "access_token" in superuser_login_data_response
    superuser_token = superuser_login_data_response["access_token"]
    superuser_headers = {"Authorization": f"Bearer {superuser_token}"}

    # 6. Attempt to GET the item by ID
    get_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    get_item_response = requests.get(get_item_url, headers=superuser_headers)
    assert get_item_response.status_code == 404
    get_item_data = get_item_response.json()
    assert get_item_data.get("detail") == "Item not found"
