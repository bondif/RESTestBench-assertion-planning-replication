import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def test_admin_delete_user_deletes_items():
    # 1. Admin authenticates and obtains an access token
    admin_login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    assert admin_login_resp.status_code == 200, f"Admin login failed: {admin_login_resp.text}"
    admin_token = admin_login_resp.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # 2. Create a non-admin user
    unique_suffix = str(uuid.uuid4())
    non_admin_email = f"nonadmin_{unique_suffix}@example.com"
    non_admin_password = "password123"
    create_user_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers=admin_headers,
        json={
            "email": non_admin_email,
            "password": non_admin_password,
            "full_name": "Non Admin User",
            "is_superuser": False,
        },
    )
    assert create_user_resp.status_code == 200, f"Failed to create non-admin user: {create_user_resp.text}"
    non_admin_user = create_user_resp.json()
    non_admin_user_id = non_admin_user["id"]

    # 3. Non-admin user authenticates
    non_admin_login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": non_admin_email,
            "password": non_admin_password,
        },
    )
    assert non_admin_login_resp.status_code == 200, f"Non-admin login failed: {non_admin_login_resp.text}"
    non_admin_token = non_admin_login_resp.json()["access_token"]
    non_admin_headers = {"Authorization": f"Bearer {non_admin_token}"}

    # 4. Non-admin user creates an item
    create_item_resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        headers=non_admin_headers,
        json={
            "title": f"Test Item {unique_suffix}",
            "description": "Item for deletion test",
        },
    )
    assert create_item_resp.status_code == 200, f"Failed to create item: {create_item_resp.text}"
    created_item = create_item_resp.json()
    item_id = created_item["id"]
    assert created_item["owner_id"] == non_admin_user_id, "Item owner does not match non-admin user"

    # 5. Admin deletes the non-admin user
    delete_user_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{non_admin_user_id}",
        headers=admin_headers,
    )
    assert delete_user_resp.status_code == 200, f"Failed to delete user: {delete_user_resp.text}"

    # 6. Verify user record is removed
    get_user_resp = requests.get(
        f"{BASE_URL}/api/v1/users/{non_admin_user_id}",
        headers=admin_headers,
    )
    assert get_user_resp.status_code == 404, f"User should be deleted, got status {get_user_resp.status_code}"

    # 7. Verify item is also deleted
    get_item_resp = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=admin_headers,
    )
    assert get_item_resp.status_code == 404, f"Item should be deleted, got status {get_item_resp.status_code}"
