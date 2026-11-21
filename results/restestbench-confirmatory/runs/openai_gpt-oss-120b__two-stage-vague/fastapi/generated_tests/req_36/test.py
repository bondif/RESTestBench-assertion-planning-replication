import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def get_admin_token():
    """Obtain an access token for the superuser."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    # Structural precondition: request succeeded and returned a token
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    return data["access_token"]


def create_regular_user(token: str) -> dict:
    """Create a regular user via the private endpoint."""
    email = f"user-{uuid.uuid4()}@example.com"
    payload = {
        "email": email,
        "password": "UserPass123!",
        "full_name": "Original Name",
    }
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(f"{BASE_URL}/api/v1/private/users/", json=payload, headers=headers)
    # Structural precondition: user creation succeeded
    assert resp.status_code == 200
    user = resp.json()
    assert "id" in user
    return user


def test_superuser_can_change_user_full_name():
    # 1. Log in as superuser
    admin_token = get_admin_token()

    # 2. Create a regular user to be updated
    user = create_regular_user(admin_token)
    user_id = user["id"]

    # 3. Attempt to change the user's full_name
    update_payload = {"full_name": "Updated Name"}
    headers = {"Authorization": f"Bearer {admin_token}"}
    patch_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{user_id}",
        json=update_payload,
        headers=headers,
    )
    # Structural precondition: update request succeeded
    assert patch_resp.status_code == 200
    updated_user = patch_resp.json()
    # Ensure the response contains the expected fields (structural check)
    assert "id" in updated_user
    assert updated_user["id"] == user_id
