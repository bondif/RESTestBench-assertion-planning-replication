import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def _login(username: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": username,
            "password": password,
        },
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    return resp.json()["access_token"]


def _create_user(token: str, email: str, password: str, full_name: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "email": email,
            "password": password,
            "full_name": full_name,
        },
    )
    assert resp.status_code == 200, f"Create user failed: {resp.text}"
    return resp.json()


def _get_user_by_id(token: str, user_id: str) -> dict:
    resp = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200, f"Get user failed: {resp.text}"
    return resp.json()


def test_non_superuser_cannot_delete_another_user():
    # Setup: create a superuser (or use existing) to create two users
    # We'll assume there's a default superuser or we create one via private endpoint if needed
    # For simplicity, let's try to login as a superuser first. If that fails, we'll create users via private endpoint.
    
    # Try to login as admin (common default)
    try:
        admin_token = _login("admin@example.com", "admin12345")
    except AssertionError:
        # If admin login fails, create a superuser via private endpoint
        resp = requests.post(
            f"{BASE_URL}/api/v1/private/users/",
            json={
                "email": "admin@example.com",
                "password": "admin12345",
                "full_name": "Admin",
                "is_verified": True,
            },
        )
        assert resp.status_code == 200, f"Create admin failed: {resp.text}"
        admin_token = _login("admin@example.com", "admin12345")

    # Create two regular users
    email1 = f"user1_{uuid.uuid4().hex[:8]}@example.com"
    email2 = f"user2_{uuid.uuid4().hex[:8]}@example.com"
    password = "password123"

    user1 = _create_user(admin_token, email1, password, "User One")
    user2 = _create_user(admin_token, email2, password, "User Two")

    # Login as user1 (non-superuser)
    user1_token = _login(email1, password)

    # Attempt to delete user2 using user1's token
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user2['id']}",
        headers={"Authorization": f"Bearer {user1_token}"},
    )

    # Assertion 1: A non-superuser cannot delete another user
    # The API should return an error (403 Forbidden or 404 Not Found)
    assert delete_resp.status_code in [403, 404], (
        f"Expected 403 or 404, got {delete_resp.status_code}: {delete_resp.text}"
    )

    # Assertion 2: The target user remains present in the system
    # Verify user2 still exists by fetching it with admin token
    user2_after = _get_user_by_id(admin_token, user2["id"])
    assert user2_after["id"] == user2["id"], "User2 was deleted but should still exist"
    assert user2_after["email"] == email2, "User2 email mismatch"
