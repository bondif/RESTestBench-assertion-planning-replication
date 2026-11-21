import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    return f"user-{uuid.uuid4()}@example.com"


def _register_user(email: str, password: str, full_name: str | None = None) -> dict:
    payload = {"email": email, "password": password}
    if full_name is not None:
        payload["full_name"] = full_name
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload)
    return resp.json()


def _login(email: str, password: str) -> str:
    data = {"username": email, "password": password}
    resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=data)
    return resp.json()["access_token"]


def _delete_user(user_id: str, token: str) -> requests.Response:
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)


def test_normal_user_cannot_delete_another_user():
    # Register first (normal) user
    email1 = _random_email()
    password1 = "Password123!"
    user1 = _register_user(email1, password1)

    # Authenticate first user to obtain access token
    token1 = _login(email1, password1)

    # Register second user
    email2 = _random_email()
    password2 = "Password123!"
    user2 = _register_user(email2, password2)

    # Attempt to delete second user using first user's token
    delete_resp = _delete_user(user2["id"], token1)

    # Verify the second user can still log in (i.e., still exists)
    _ = _login(email2, password2)

    # The test does not assert on response contents because the
    # expected behavior is defined only by the (empty) planned_assertions list.
    # Any failure in the above steps will raise an exception and cause the test to fail.
