import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_signup_login_create_item_delete_user_item_not_found():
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
    assert signup_response.status_code == 200, f"Signup failed: {signup_response.text}"

    # 2. Authenticate to get a token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # 3. Create an item using that token
    create_item_url = f"{BASE_URL}/api/v1/items/"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    item_payload = {
        "title": "Test Item",
        "description": "A test item for deletion verification"
    }
    create_item_response = requests.post(create_item_url, json=item_payload, headers=headers)
    assert create_item_response.status_code == 200, f"Item creation failed: {create_item_response.text}"
    item_data = create_item_response.json()
    item_id = item_data.get("id")
    assert item_id is not None, "Item ID not found in creation response"

    # 4. Delete the user's own account via DELETE /api/v1/users/me
    delete_user_url = f"{BASE_URL}/api/v1/users/me"
    delete_user_response = requests.delete(delete_user_url, headers=headers)
    assert delete_user_response.status_code == 200, f"User deletion failed: {delete_user_response.text}"
    delete_user_data = delete_user_response.json()
    assert delete_user_data.get("message") == "User deleted successfully", \
        f"Unexpected message: {delete_user_data.get('message')}"

    # 5. Login as superuser (admin@example.com / password123)
    superuser_login_url = f"{BASE_URL}/api/v1/login/access-token"
    superuser_login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    superuser_login_response = requests.post(superuser_login_url, data=superuser_login_data)
    assert superuser_login_response.status_code == 200, f"Superuser login failed: {superuser_login_response.text}"
    superuser_token_data = superuser_login_response.json()
    superuser_access_token = superuser_token_data.get("access_token")
    assert superuser_access_token is not None, "Superuser access token not found"

    # 6. Attempt to GET the item by ID
    get_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    superuser_headers = {
        "Authorization": f"Bearer {superuser_access_token}"
    }
    get_item_response = requests.get(get_item_url, headers=superuser_headers)
    assert get_item_response.status_code == 404, f"Expected 404 but got {get_item_response.status_code}"
    get_item_data = get_item_response.json()
    assert get_item_data.get("detail") == "Item not found", \
        f"Unexpected detail: {get_item_data.get('detail')}"
