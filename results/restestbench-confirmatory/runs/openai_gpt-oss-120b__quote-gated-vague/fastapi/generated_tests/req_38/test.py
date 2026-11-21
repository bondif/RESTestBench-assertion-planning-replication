import pytest
import requests

BASE_URL = "http://localhost:8000"


def login_admin():
    """Obtain an access token for the admin user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    assert resp.status_code == 200, "Admin login failed"
    token = resp.json().get("access_token")
    assert token, "No access token returned for admin"
    return token


def create_user(email: str, password: str, full_name: str):
    """Create a regular user via the public endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/private/users/",
        json={
            "email": email,
            "password": password,
            "full_name": full_name,
        },
    )
    assert resp.status_code == 200, f"User creation failed for {email}"
    data = resp.json()
    # The response schema is UserPublic, which contains the user id.
    user_id = data.get("id")
    assert user_id, f"No user id returned for {email}"
    return user_id


def patch_user_email(user_id: str, new_email: str, token: str):
    """Attempt to change a user's email."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{user_id}",
        json={"email": new_email},
        headers=headers,
    )
    return resp


def test_admin_cannot_change_email_to_existing():
    """
    Verify that an admin cannot change a user's email to an email already used by another user.
    """
    # 1. Log in as admin and obtain a token.
    admin_token = login_admin()

    # 2. Create two distinct users.
    user1_email = "user1@example.com"
    user2_email = "user2@example.com"
    user1_id = create_user(user1_email, "Password1!", "User One")
    user2_id = create_user(user2_email, "Password2!", "User Two")

    # 3. Attempt to change user1's email to user2's email using the admin token.
    resp = patch_user_email(user1_id, user2_email, admin_token)

    # 4. The operation must be rejected. The exact status code may vary (e.g., 422),
    #    but it must not be a successful 200 response.
    assert resp.status_code != 200, (
        f"Admin was able to set duplicate email; status {resp.status_code}"
    )
