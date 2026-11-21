import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup_user(email: str, password: str, full_name: str = "Test User"):
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()  # returns a UserPublic schema


def _login_user(username: str, password: str):
    """Obtain an access token for a user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    resp.raise_for_status()
    return resp.json()["access_token"]  # Token schema


def _delete_user(token: str, user_id: str):
    """Attempt to delete a user given an auth token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)


def test_user_cannot_delete_another_user():
    """
    Ensure a user cannot delete another user.
    Steps:
    1. Register two distinct users.
    2. Log in as the first user to obtain a token.
    3. Attempt to delete the second user using the first user's token.
    4. Verify that the deletion does not succeed (status code is not 200).
    """
    # 1. Register user A
    user_a = _signup_user(
        email="user_a@example.com",
        password="StrongPass123!",
        full_name="User A",
    )
    # 1. Register user B
    user_b = _signup_user(
        email="user_b@example.com",
        password="StrongPass123!",
        full_name="User B",
    )

    # 2. Log in as user A
    token_a = _login_user(username="user_a@example.com", password="StrongPass123!")

    # 3. Attempt to delete user B with user A's token
    delete_resp = _delete_user(token=token_a, user_id=user_b["id"])

    # 4. Assert that the operation was not successful.
    # The API should prevent deleting another user, so any non‑200 response is acceptable.
    assert delete_resp.status_code != 200, (
        f"Unexpected success: user A was able to delete user B (status {delete_resp.status_code})"
    )
