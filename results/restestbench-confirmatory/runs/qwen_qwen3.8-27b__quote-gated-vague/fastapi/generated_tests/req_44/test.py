import pytest
import requests
import uuid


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
    assert resp.status_code == 200, f"User creation failed: {resp.text}"
    return resp.json()


def test_user_cannot_delete_another_user():
    # Create a superuser to manage users
    superuser_email = f"superuser_{uuid.uuid4().hex[:8]}@example.com"
    superuser_password = "superpass123"
    superuser_full_name = "Super User"

    # Create superuser via signup (no auth needed)
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": superuser_email,
            "password": superuser_password,
            "full_name": superuser_full_name,
        },
    )
    assert resp.status_code == 200, f"Superuser signup failed: {resp.text}"
    superuser_data = resp.json()
    superuser_id = superuser_data["id"]

    # Login as superuser
    superuser_token = _login(superuser_email, superuser_password)

    # Create a regular user
    regular_email = f"regular_{uuid.uuid4().hex[:8]}@example.com"
    regular_password = "regularpass123"
    regular_full_name = "Regular User"

    regular_user = _create_user(superuser_token, regular_email, regular_password, regular_full_name)
    regular_user_id = regular_user["id"]

    # Login as the regular user
    regular_token = _login(regular_email, regular_password)

    # Attempt to delete the superuser (another user) as the regular user
    resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{superuser_id}",
        headers={"Authorization": f"Bearer {regular_token}"},
    )

    # A user is prevented from deleting another user's account.
    # The request should be rejected (403 Forbidden or 404 Not Found, etc.)
    assert resp.status_code in (403, 404, 401), (
        f"Expected deletion of another user to be prevented, but got status {resp.status_code}: {resp.text}"
    )
