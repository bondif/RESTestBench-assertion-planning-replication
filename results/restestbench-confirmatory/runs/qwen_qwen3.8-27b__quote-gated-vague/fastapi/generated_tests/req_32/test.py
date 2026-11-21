import pytest
import requests
import uuid


BASE_URL = "http://localhost:8000"


def _create_user(email: str, password: str, full_name: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"Failed to create user: {resp.text}"
    return resp.json()


def _login(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Failed to login: {resp.text}"
    return resp.json()["access_token"]


def test_cannot_change_email_to_existing():
    suffix = str(uuid.uuid4())
    email_a = f"user_a_{suffix}@example.com"
    email_b = f"user_b_{suffix}@example.com"
    password = "Str0ngPass123"

    # Create two distinct users
    user_a = _create_user(email_a, password, "User A")
    user_b = _create_user(email_b, password, "User B")

    # Authenticate as user A
    token_a = _login(email_a, password)
    headers = {"Authorization": f"Bearer {token_a}"}

    # Attempt to change user A's email to user B's email
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        headers=headers,
        json={"email": email_b},
    )

    # The update must be rejected (not a 2xx success)
    assert resp.status_code >= 400, (
        f"Expected non-2xx response when updating email to an already-registered address, "
        f"but got {resp.status_code}: {resp.text}"
    )
