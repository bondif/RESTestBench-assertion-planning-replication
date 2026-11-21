import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_admin_cannot_change_user_email_to_existing_email():
    # Login as admin
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    assert login_response.status_code == 200, "Admin login failed"
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create a second user to have an existing email to conflict with
    second_user_email = "second_user@example.com"
    create_user_response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers=headers,
        json={
            "email": second_user_email,
            "password": "password123",
            "full_name": "Second User",
        },
    )
    assert create_user_response.status_code == 200, "Failed to create second user"
    second_user = create_user_response.json()
    second_user_id = second_user["id"]

    # Get the admin's own user info to get admin's user id
    me_response = requests.get(f"{BASE_URL}/api/v1/users/me", headers=headers)
    assert me_response.status_code == 200, "Failed to get admin user info"
    admin_user = me_response.json()
    admin_user_id = admin_user["id"]

    # Attempt to update the second user's email to the admin's email (which is already used)
    update_response = requests.patch(
        f"{BASE_URL}/api/v1/users/{second_user_id}",
        headers=headers,
        json={
            "email": admin_user["email"],
        },
    )

    # The update should fail because the email is already in use
    assert update_response.status_code != 200, "Admin was able to change user's email to an already used email"
