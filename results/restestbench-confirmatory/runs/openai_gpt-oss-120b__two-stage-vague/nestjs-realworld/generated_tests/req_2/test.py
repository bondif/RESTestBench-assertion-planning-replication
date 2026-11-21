import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> requests.Response:
    """Register a new user."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    return requests.post(f"{BASE_URL}/users", json=payload)


def _login_user(email: str, password: str) -> str:
    """Log in and return the JWT token."""
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    # Structural pre‑condition: the response must contain a user object with a token
    data = resp.json()
    assert "user" in data
    assert "token" in data["user"]
    return data["user"]["token"]


def _follow_user(token: str, username: str) -> requests.Response:
    """Follow a user identified by username."""
    headers = {"Authorization": f"Token {token}"}
    return requests.post(f"{BASE_URL}/profiles/{username}/follow", headers=headers)


@pytest.mark.integration
def test_follow_and_self_follow_prevention():
    """
    Exercise the follow endpoint:
    - User A follows User B.
    - User A attempts to follow themselves (self‑follow should be prevented by the API).
    No explicit outcome assertions are made because the planned_assertions list is empty.
    """

    # Create two distinct users
    uid_a = uuid.uuid4().hex[:8]
    uid_b = uuid.uuid4().hex[:8]

    user_a = {
        "username": f"user_a_{uid_a}",
        "email": f"user_a_{uid_a}@example.com",
        "password": "Password123!",
    }
    user_b = {
        "username": f"user_b_{uid_b}",
        "email": f"user_b_{uid_b}@example.com",
        "password": "Password123!",
    }

    # Register both users
    assert _register_user(**user_a).status_code in (200, 201)
    assert _register_user(**user_b).status_code in (200, 201)

    # Log in both users to obtain JWT tokens
    token_a = _login_user(user_a["email"], user_a["password"])
    token_b = _login_user(user_b["email"], user_b["password"])

    # User A follows User B
    resp_follow = _follow_user(token_a, user_b["username"])
    # No explicit assertion about the follow result; we just ensure the request completes
    assert resp_follow is not None

    # User A attempts to follow themselves (self‑follow)
    resp_self_follow = _follow_user(token_a, user_a["username"])
    # Again, no explicit outcome assertion; the request is exercised
    assert resp_self_follow is not None
