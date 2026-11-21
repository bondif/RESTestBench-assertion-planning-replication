import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"


def test_user_deletion_cascades_to_items():
    """
    Test that deleting a user also deletes their items.
    
    Steps:
    1. Register a new user
    2. Login to get a token
    3. Create an item using that token
    4. Store the item ID
    5. Delete the user's own account
    6. Verify 200 status with message 'User deleted successfully'
    7. Login as superuser (admin@example.com / password123)
    8. Attempt to GET the item by ID
    9. Verify it returns 404 with detail 'Item not found'
    """
    # Generate unique email for the test user
    unique_id = str(uuid.uuid4())
    test_email = f"test_user_{unique_id}@example.com"
    test_password = "password123"
    test_full_name = "Test User"

    # Step 1: Register a new user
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
    assert user_data["email"] == test_email, "Email mismatch in signup response"

    # Step 2: Login to get a token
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
        "description": "This is a test item for deletion cascade test"
    }
    create_item_response = requests.post(create_item_url, json=item_payload, headers=user_headers)
    assert create_item_response.status_code == 200, f"Item creation failed: {create_item_response.text}"
    item_data = create_item_response.json()
    assert "id" in item_data, "Item ID not found in create item response"
    item_id = item_data["id"]
    assert item_data["title"] == item_payload["title"], "Item title mismatch"
    assert item_data["owner_id"] == user_data["id"], "Item owner ID mismatch"

    # Step 4: Store the item ID (already stored in item_id variable)

    # Step 5: Delete the user's own account
    delete_user_url = f"{BASE_URL}/api/v1/users/me"
    delete_user_response = requests.delete(delete_user_url, headers=user_headers)
    assert delete_user_response.status_code == 200, f"User deletion failed: {delete_user_response.text}"
    delete_user_data = delete_user_response.json()
    assert "message" in delete_user_data, "Message not found in delete user response"
    assert delete_user_data["message"] == "User deleted successfully", \
        f"Unexpected message: {delete_user_data['message']}"

    # Step 6: Verify 200 status with message 'User deleted successfully' (already done above)

    # Step 7: Login as superuser (admin@example.com / password123)
    admin_email = "admin@example.com"
    admin_password = "password123"
    admin_login_data = {
        "username": admin_email,
        "password": admin_password
    }
    admin_login_response = requests.post(login_url, data=admin_login_data)
    assert admin_login_response.status_code == 200, f"Admin login failed: {admin_login_response.text}"
    admin_token_data = admin_login_response.json()
    assert "access_token" in admin_token_data, "Access token not found in admin login response"
    admin_token = admin_token_data["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # Step 8: Attempt to GET the item by ID
    get_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    get_item_response = requests.get(get_item_url, headers=admin_headers)

    # Step 9: Verify it returns 404 with detail 'Item not found'
    assert get_item_response.status_code == 404, \
        f"Expected 404 but got {get_item_response.status_code}: {get_item_response.text}"
    error_data = get_item_response.json()
    assert "detail" in error_data, "Detail not found in error response"
    assert error_data["detail"] == "Item not found", \
        f"Unexpected detail: {error_data['detail']}"
