import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_deleting_user_as_admin_deletes_their_items():
    # Step 1: Login as admin
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
            "grant_type": "password"
        }
    )
    assert login_response.status_code == 200, f"Admin login failed: {login_response.text}"
    token_data = login_response.json()
    admin_token = token_data["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # Step 2: Create a new user
    new_user_email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    new_user_password = "password123"
    create_user_response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers=admin_headers,
        json={
            "email": new_user_email,
            "password": new_user_password,
            "full_name": "Test User"
        }
    )
    assert create_user_response.status_code == 200, f"Failed to create user: {create_user_response.text}"
    new_user_data = create_user_response.json()
    new_user_id = new_user_data["id"]

    # Step 3: Login as the new user
    new_user_login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": new_user_email,
            "password": new_user_password,
            "grant_type": "password"
        }
    )
    assert new_user_login_response.status_code == 200, f"New user login failed: {new_user_login_response.text}"
    new_user_token_data = new_user_login_response.json()
    new_user_token = new_user_token_data["access_token"]
    new_user_headers = {"Authorization": f"Bearer {new_user_token}"}

    # Step 4: Create an item for the new user
    item_title = f"Test Item {uuid.uuid4().hex[:8]}"
    create_item_response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        headers=new_user_headers,
        json={
            "title": item_title,
            "description": "Test item description"
        }
    )
    assert create_item_response.status_code == 200, f"Failed to create item: {create_item_response.text}"
    item_data = create_item_response.json()
    item_id = item_data["id"]

    # Step 5: Verify the item exists
    get_item_response = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=new_user_headers
    )
    assert get_item_response.status_code == 200, f"Item not found after creation: {get_item_response.text}"

    # Step 6: Delete the user as admin
    delete_user_response = requests.delete(
        f"{BASE_URL}/api/v1/users/{new_user_id}",
        headers=admin_headers
    )
    assert delete_user_response.status_code == 200, f"Failed to delete user: {delete_user_response.text}"

    # Step 7: Verify the item is deleted
    # Try to get the item as admin (since the user is deleted, we can't use their token)
    get_deleted_item_response = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=admin_headers
    )
    # The item should be deleted, so we expect a 404 or similar error
    assert get_deleted_item_response.status_code == 404, f"Item still exists after user deletion: {get_deleted_item_response.text}"
