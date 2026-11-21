import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def signup_user(email: str, password: str, full_name: str) -> dict:
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()  # contains at least the user "id"


def login_user(username: str, password: str) -> str:
    """Obtain an access token for a user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def delete_user(user_id: str, token: str) -> requests.Response:
    """Attempt to delete a user using the supplied bearer token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)


def test_user_cannot_delete_another_user():
    # ----------------------------------------------------------------------
    # Arrange – create two distinct users and obtain a token for the first.
    # ----------------------------------------------------------------------
    pwd = "StrongPass123!"
    user_a = signup_user(
        email=f"user_a_{uuid.uuid4()}@example.com",
        password=pwd,
        full_name="User A",
    )
    user_b = signup_user(
        email=f"user_b_{uuid.uuid4()}@example.com",
        password=pwd,
        full_name="User B",
    )

    token_a = login_user(username=user_a["email"], password=pwd)

    # ----------------------------------------------------------------------
    # Act – user A tries to delete user B.
    # ----------------------------------------------------------------------
    response = delete_user(user_id=user_b["id"], token=token_a)

    # ----------------------------------------------------------------------
    # Assert – the operation must not succeed (no 200) and must return a
    # non‑success status code indicating the action is not permitted.
    # ----------------------------------------------------------------------
    assert response.status_code != 200, "Delete operation unexpectedly succeeded"
    # Any 4xx/5xx status is acceptable; common ones are 403, 404, 422.
    assert response.status_code >= 400, "Expected a client or server error status code"
