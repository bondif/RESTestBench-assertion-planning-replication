import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup(email: str, password: str, full_name: str | None = None):
    payload = {"email": email, "password": password}
    if full_name is not None:
        payload["full_name"] = full_name
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload)
    # structural precondition: response must contain a user id
    data = resp.json()
    assert "id" in data
    return data["id"]


def _login(email: str, password: str):
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    data = resp.json()
    # structural precondition: response must contain an access token
    assert "access_token" in data
    return data["access_token"]


def test_normal_user_cannot_delete_another_user():
    # Register first (normal) user
    user1_email = "user1@example.com"
    user1_password = "Password123!"
    user1_id = _signup(user1_email, user1_password, full_name="User One")

    # Authenticate first user
    user1_token = _login(user1_email, user1_password)

    # Register second user
    user2_email = "user2@example.com"
    user2_password = "Password123!"
    user2_id = _signup(user2_email, user2_password, full_name="User Two")

    # Attempt to delete second user with first user's token
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user2_id}",
        headers={"Authorization": f"Bearer {user1_token}"},
    )
    # No assertions about status or body per the empty planned_assertions list

    # Verify the second user still exists by logging in as that user
    _login(user2_email, user2_password)
