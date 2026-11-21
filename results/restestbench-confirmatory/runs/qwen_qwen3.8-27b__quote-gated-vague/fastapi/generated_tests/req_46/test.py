import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def test_delete_own_account_deletes_items():
    # Create a new user via signup
    email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    password = "password123"
    full_name = "Test User"

    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email,
            "password": password,
            "full_name": full_name
        }
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    user_data = signup_resp.json()
    user_id = user_data["id"]

    # Login as the new user to get access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email,
            "password": password
        }
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token_data = login_resp.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Create an item owned by this user
    item_title = f"Test Item {uuid.uuid4().hex[:8]}"
    create_item_resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        headers=headers,
        json={
            "title": item_title,
            "description": "Test item for deletion"
        }
    )
    assert create_item_resp.status_code == 200, f"Create item failed: {create_item_resp.text}"
    item_data = create_item_resp.json()
    item_id = item_data["id"]
    assert item_data["owner_id"] == user_id, "Item owner does not match user"

    # Verify item exists
    get_item_resp = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers
    )
    assert get_item_resp.status_code == 200, f"Get item failed: {get_item_resp.text}"

    # Delete the user's own account
    delete_user_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers=headers
    )
    assert delete_user_resp.status_code == 200, f"Delete user failed: {delete_user_resp.text}"

    # Verify the item is deleted by trying to access it
    # Since the user is deleted, we need to use admin or another user to check
    # But the requirement says "all their items should also be deleted"
    # We can verify by checking if the item no longer exists
    
    # Login as admin to verify item deletion
    admin_login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123"
        }
    )
    assert admin_login_resp.status_code == 200, f"Admin login failed: {admin_login_resp.text}"
    admin_token_data = admin_login_resp.json()
    admin_access_token = admin_token_data["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_access_token}"}

    # Try to get the item - should fail if deleted
    get_deleted_item_resp = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=admin_headers
    )
    # The item should be deleted, so we expect a 404 or similar error
    assert get_deleted_item_resp.status_code == 404, f"Item should be deleted but got status {get_deleted_item_resp.status_code}: {get_deleted_item_resp.text}"
