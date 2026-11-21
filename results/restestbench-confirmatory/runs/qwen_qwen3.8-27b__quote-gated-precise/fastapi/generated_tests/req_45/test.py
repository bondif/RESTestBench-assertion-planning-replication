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
    
    # Assertion: The signup operation returns a successful status code.
    assert signup_response.status_code == 200, f"Signup failed with status {signup_response.status_code}: {signup_response.text}"
    
    user_data = signup_response.json()
    user_id = user_data["id"]

    # 2. Authenticate to get a token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assertion: The authentication operation returns a token.
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    token_data = login_response.json()
    user_token = token_data["access_token"]
    assert user_token, "No access token returned in login response"

    # 3. Create an item using that token
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {
        "title": "Test Item",
        "description": "An item for testing"
    }
    headers = {
        "Authorization": f"Bearer {user_token}"
    }
    create_item_response = requests.post(create_item_url, json=item_payload, headers=headers)
    
    # Assertion: The item creation operation succeeds using the user's token.
    assert create_item_response.status_code == 200, f"Item creation failed with status {create_item_response.status_code}: {create_item_response.text}"
    
    item_data = create_item_response.json()
    item_id = item_data["id"]
    
    # Assertion: The item creation response contains an item ID that is stored for later use.
    assert item_id, "No item ID returned in item creation response"

    # 4. Authenticate as superuser
    superuser_email = "admin@example.com"
    superuser_password = "password123"
    superuser_login_data = {
        "username": superuser_email,
        "password": superuser_password
    }
    superuser_login_response = requests.post(login_url, data=superuser_login_data)
    assert superuser_login_response.status_code == 200, f"Superuser login failed with status {superuser_login_response.status_code}: {superuser_login_response.text}"
    superuser_token_data = superuser_login_response.json()
    superuser_token = superuser_token_data["access_token"]
    assert superuser_token, "No access token returned in superuser login response"

    # 5. Delete the user by ID as superuser
    delete_user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    superuser_headers = {
        "Authorization": f"Bearer {superuser_token}"
    }
    delete_user_response = requests.delete(delete_user_url, headers=superuser_headers)
    
    # Assertion: The user deletion operation returns a 200 status code.
    assert delete_user_response.status_code == 200, f"User deletion failed with status {delete_user_response.status_code}: {delete_user_response.text}"
    
    delete_user_data = delete_user_response.json()
    
    # Assertion: The user deletion response contains the message 'User deleted successfully'.
    assert delete_user_data.get("message") == "User deleted successfully", f"Unexpected message in deletion response: {delete_user_data}"

    # 6. Attempt to GET the item by ID using the superuser token
    get_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    get_item_response = requests.get(get_item_url, headers=superuser_headers)
    
    # Assertion: The GET item operation returns a 404 status code after the user is deleted.
    assert get_item_response.status_code == 404, f"Expected 404 but got {get_item_response.status_code}: {get_item_response.text}"
    
    get_item_data = get_item_response.json()
    
    # Assertion: The GET item response contains the detail 'Item not found'.
    assert get_item_data.get("detail") == "Item not found", f"Unexpected detail in 404 response: {get_item_data}"
