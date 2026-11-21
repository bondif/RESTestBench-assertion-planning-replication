import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
CREATE_USER_URL = f"{BASE_URL}/api/v1/users/"
PATCH_USER_URL = f"{BASE_URL}/api/v1/users/{{user_id}}"


def get_admin_token():
    """Obtain an access token for the admin (superuser) account."""
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    resp = requests.post(LOGIN_URL, data=payload)
    # structural precondition: login must succeed and return a token
    assert resp.status_code == 200, "admin login failed"
    token_data = resp.json()
    assert "access_token" in token_data, "no access token in login response"
    return token_data["access_token"]


def create_regular_user(token: str):
    """Create a normal (non‑superuser) account using the admin token."""
    email = f"testuser-{uuid.uuid4()}@example.com"
    user_payload = {
        "email": email,
        "password": "testpass123",
        "full_name": "Original Name",
        "is_superuser": False,
    }
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(CREATE_USER_URL, json=user_payload, headers=headers)
    assert resp.status_code == 200, "user creation failed"
    user_data = resp.json()
    assert "id" in user_data, "created user response missing id"
    return user_data["id"]


def test_superuser_can_change_user_full_name():
    """
    Verify that a superuser (admin) can change the full_name of a registered user.
    """
    # 1. Log in as admin (superuser)
    admin_token = get_admin_token()

    # 2. Create a regular user to operate on
    user_id = create_regular_user(admin_token)

    # 3. Attempt to change the user's full_name using the admin token
    new_full_name = "Updated Name"
    patch_payload = {"full_name": new_full_name}
    headers = {"Authorization": f"Bearer {admin_token}"}
    resp = requests.patch(
        PATCH_USER_URL.format(user_id=user_id),
        json=patch_payload,
        headers=headers,
    )

    # 4. Assertions that demonstrate the claim:
    #    - The request succeeds (200)
    #    - The returned user object reflects the updated full_name
    assert resp.status_code == 200, "superuser failed to patch user"
    updated_user = resp.json()
    assert (
        updated_user.get("full_name") == new_full_name
    ), "full_name was not updated by superuser"
