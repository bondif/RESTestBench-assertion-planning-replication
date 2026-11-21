import pytest
import requests
import uuid


BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"Failed to register user: {resp.text}"
    return resp.json()


def _login(username: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    assert resp.status_code == 200, f"Failed to login: {resp.text}"
    return resp.json()["access_token"]


def test_registered_user_cannot_retrieve_another_user_by_id():
    # Create two distinct users
    email1 = f"user1_{uuid.uuid4().hex[:8]}@example.com"
    email2 = f"user2_{uuid.uuid4().hex[:8]}@example.com"
    password = "Str0ngPass123!"

    user1 = _register_user(email1, password, "User One")
    user2 = _register_user(email2, password, "User Two")

    # Ensure we have distinct ids
    assert user1["id"] != user2["id"], "Test setup error: users should have distinct ids"

    # Login as user1
    token = _login(email1, password)
    headers = {"Authorization": f"Bearer {token}"}

    # Attempt to retrieve user2 by id as user1
    resp = requests.get(
        f"{BASE_URL}/api/v1/users/{user2['id']}",
        headers=headers,
    )

    # A registered (non-superuser) user should not be able to retrieve another user by id.
    # The API should deny access, typically with 403 Forbidden or 404 Not Found.
    assert resp.status_code in (403, 404), (
        f"Expected 403 or 404 when a registered user tries to retrieve another user by id, "
        f"but got {resp.status_code}: {resp.text}"
    )
