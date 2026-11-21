import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"


def test_signup_create_item_delete_user_verify_item_not_found():
    """
    Test scenario:
    1. Register a new user via signup
    2. Authenticate to get a token
    3. Create an item using that token
    4. Store the item ID from the response
    5. As superuser (admin@example.com / password123), delete the user by ID
    6. Verify 200 status with message 'User deleted successfully'
    7. Using the superuser token, attempt to GET the item by ID
    8. Verify it returns 404 with detail 'Item not found'
    """
    # Generate unique email for the test user
    unique_id = str(uuid.uuid4())
    test_email = f"test_user_{unique_id}@example.com"
    test_password = "password123"
    test_full_name = "Test User"

    # Step 1: Register a new user via signup
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": test_email,
        "password": test_password,
        "full_name": test_full_name
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    assert signup_response.status_code == 200, f"Signup failed: {signup_response.text}"
    user_data = signup_response.json()
    assert "id" in user_data, "User ID not found in signup response"
    assert "email" in user_data, "Email not found in signup response"
    assert user_data["email"] == test_email, "Email mismatch in signup response"
    user_id = user_data["id"]

    # Step 2: Authenticate to get a token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": test_email,
        "password": test_password
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    user_token = token_data["access_token"]
    user_headers = {"Authorization": f"Bearer {user_token}"}

    # Step 3: Create an item using that token
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {
        "title": f"Test Item {unique_id}",
        "description": "This is a test item"
    }
    create_item_response = requests.post(create_item_url, json=item_payload, headers=user_headers)
    assert create_item_response.status_code == 200, f"Create item failed: {create_item_response.text}"
    item_data = create_item_response.json()
    assert "id" in item_data, "Item ID not found in create item response"
    assert "title" in item_data, "Title not found in create item response"
    assert item_data["title"] == item_payload["title"], "Title mismatch in create item response"
    item_id = item_data["id"]

    # Step 4: Store the item ID (already stored in item_id variable)

    # Step 5: As superuser, delete the user by ID
    # First, login as superuser
    superuser_email = "admin@example.com"
    superuser_password = "password123"
    superuser_login_data = {
        "username": superuser_email,
        "password": superuser_password
    }
    superuser_login_response = requests.post(login_url, data=superuser_login_data)
    assert superuser_login_response.status_code == 200, f"Superuser login failed: {superuser_login_response.text}"
    superuser_token_data = superuser_login_response.json()
    assert "access_token" in superuser_token_data, "Access token not found in superuser login response"
    superuser_token = superuser_token_data["access_token"]
    superuser_headers = {"Authorization": f"Bearer {superuser_token}"}

    # Delete the user
    delete_user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    delete_user_response = requests.delete(delete_user_url, headers=superuser_headers)
    assert delete_user_response.status_code == 200, f"Delete user failed: {delete_user_response.text}"
    delete_user_data = delete_user_response.json()
    assert "message" in delete_user_data, "Message not found in delete user response"
    assert delete_user_data["message"] == "User deleted successfully", f"Unexpected message: {delete_user_data['message']}"

    # Step 6: Verify 200 status with message 'User deleted successfully' (already done above)

    # Step 7: Using the superuser token, attempt to GET the item by ID
    get_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    get_item_response = requests.get(get_item_url, headers=superuser_headers)

    # Step 8: Verify it returns 404 with detail 'Item not found'
    assert get_item_response.status_code == 404, f"Expected 404 but got {get_item_response.status_code}: {get_item_response.text}"
    error_data = get_item_response.json()
    assert "detail" in error_data, "Detail not found in error response"
    assert error_data["detail"] == "Item not found", f"Unexpected detail: {error_data['detail']}"
