import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_superuser_can_change_user_full_name():
    # ---------- 1. Authenticate as superuser ----------
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert "access_token" in login_json, "Missing access_token in login response"
    admin_token = login_json["access_token"]
    auth_header = {"Authorization": f"Bearer {admin_token}"}

    # ---------- 2. Create a regular user ----------
    user_email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    user_password = "TestPass123!"
    create_user_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json={
            "email": user_email,
            "password": user_password,
            "full_name": "Original Name",
        },
        headers=auth_header,
    )
    assert create_user_resp.status_code == 200, f"User creation failed: {create_user_resp.text}"
    user_data = create_user_resp.json()
    # Verify required fields in created user
    for field in ("id", "email", "full_name"):
        assert field in user_data, f"Created user missing field '{field}'"
    assert user_data["email"] == user_email
    assert user_data["full_name"] == "Original Name"
    user_id = user_data["id"]

    # ---------- 3. Update the user's full_name as superuser ----------
    new_full_name = "Updated Name"
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{user_id}",
        json={"full_name": new_full_name},
        headers=auth_header,
    )
    assert update_resp.status_code == 200, f"Update failed: {update_resp.text}"
    updated_user = update_resp.json()
    # Verify response structure and updated value
    for field in ("id", "email", "full_name"):
        assert field in updated_user, f"Updated user missing field '{field}'"
    assert updated_user["id"] == user_id, "User ID changed after update"
    assert updated_user["email"] == user_email, "User email changed unexpectedly"
    assert updated_user["full_name"] == new_full_name, "full_name was not updated"

    # ---------- 4. Retrieve the user to double‑check ----------
    get_resp = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=auth_header,
    )
    assert get_resp.status_code == 200, f"Fetching user failed: {get_resp.text}"
    fetched_user = get_resp.json()
    assert fetched_user["full_name"] == new_full_name, "Fetched user does not reflect updated full_name"
