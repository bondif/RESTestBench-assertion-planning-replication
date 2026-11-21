import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _random_user():
    """Generate a unique user payload."""
    uid = uuid.uuid4().hex[:8]
    return {
        "user": {
            "username": f"user_{uid}",
            "email": f"{uid}@example.com",
            "password": "Password123!",
        }
    }


def _register(user_payload):
    """Register a new user and return the response JSON."""
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201, f"Registration failed: {resp.text}"
    return resp.json()["user"]


def _login(email, password):
    """Log in and return the JWT token string."""
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    return resp.json()["user"]["token"]


def _follow(token, username):
    """Follow a user; returns the full response object."""
    headers = {"Authorization": f"Token {token}"}
    return requests.post(f"{BASE_URL}/profiles/{username}/follow", headers=headers)


def _get_profile(token, username):
    """Retrieve a profile; returns the JSON payload."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.get(f"{BASE_URL}/profiles/{username}", headers=headers)
    assert resp.status_code == 200, f"Get profile failed: {resp.text}"
    return resp.json()["profile"]


@pytest.mark.integration
def test_follow_and_self_follow_prevention():
    """
    Verify that:
    1. Following another user updates the profile's `following` status to true.
    2. The system prevents a user from following themselves.
    """

    # ----- Setup: create two distinct users -----
    user_a_payload = _random_user()
    user_b_payload = _random_user()

    user_a = _register(user_a_payload)
    user_b = _register(user_b_payload)

    token_a = _login(user_a["email"], user_a_payload["user"]["password"])
    token_b = _login(user_b["email"], user_b_payload["user"]["password"])

    # ----- Exercise: user A follows user B -----
    follow_resp = _follow(token_a, user_b["username"])
    # The API may return 200 or 201 on success; both are acceptable.
    assert follow_resp.status_code in (200, 201), f"Follow failed: {follow_resp.text}"
    follow_json = follow_resp.json()
    assert "profile" in follow_json, "Missing profile in follow response"
    assert follow_json["profile"]["following"] is True, "Following status not set to true after follow"

    # Verify via a direct profile fetch that the following flag is true.
    profile_b = _get_profile(token_a, user_b["username"])
    assert profile_b["following"] is True, "Profile following flag not true after follow"

    # ----- Exercise: user A attempts to follow themselves -----
    self_follow_resp = _follow(token_a, user_a["username"])

    # The system should prevent self‑following. Accept any non‑success status.
    assert self_follow_resp.status_code not in (200, 201), (
        "Self‑follow was allowed, but should be prevented"
    )
