```python
import uuid
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Response missing 'user' key"
    return data["user"]


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data and "token" in data["user"], "Login response malformed"
    return data["user"]["token"]


def _get_profile(username: str, token: str) -> dict:
    headers = {"Authorization": f"Token {token}"}
    resp = requests.get(f"{BASE_URL}/profiles/{username}", headers=headers)
    assert resp.status_code == 200, f"Get profile failed: {resp.text}"
    data = resp.json()
    assert "profile" in data, "Profile response missing 'profile' key"
    return data["profile"]


def _follow_user(username: str, token: str) -> dict:
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/profiles/{username}/follow", headers=headers)
    assert resp.status_code in (200, 201), f"Follow failed: {resp.text}"
    data = resp.json()
    assert "profile" in data, "Follow response missing 'profile' key"
    return data["profile"]


def _unfollow_user(username: str, token: str) -> dict:
    headers = {"Authorization": f"Token {token}"}
    resp = requests.delete(f"{BASE_URL}/profiles/{username}/follow", headers=headers)
    assert resp.status_code == 200, f"Unfollow failed: {resp.text}"
    data = resp.json()
    assert "profile" in data, "Unfollow response missing 'profile' key"
    return data["profile"]


def test_profile_following_and_self_follow_prevention():
    # Create two distinct users
    pwd = "Password123!"
    user_a = {
        "username": f"usera_{uuid.uuid4().hex[:8]}",
        "email": f"usera_{uuid.uuid4().hex[:8]}@example.com",
        "password": pwd,
    }
    user_b = {
        "username": f"userb_{uuid.uuid4().hex[:8]}",
        "email": f"userb_{uuid.uuid4().hex[:8]}@example.com",
        "password": pwd,
    }

    # Register both users
    _register_user(**user_a)
    _register_user(**user_b)

    # Login both users
    token_a = _login_user(user_a["email"], user_a["password"])
    token_b = _login_user(user_b["email"], user_b["password"])

    # --------- Follow flow ----------
    # User A follows User B
    profile_after_follow = _follow_user(user_b["username"], token_a)
    assert profile_after_follow["username"] == user_b["username"]
    assert isinstance(profile_after_follow["following"], bool)
    assert profile_after_follow["following"] is True

    # Verify via GET that following flag is true for User A viewing B
    profile_via_get = _get_profile(user_b["username"], token_a)
    assert profile_via_get["following"] is True

    # User A unfollows User B
    profile_after_unfollow = _unfollow_user(user_b["username"], token_a)
    assert profile_after_unfollow["following"] is False

    # Verify via GET that following flag is false again
    profile_via_get = _get_profile(user_b["username"], token_a)
    assert profile_via_get["following"] is False

    # --------- Self‑follow prevention ----------
    # Attempt to follow oneself (User A follows User A)
    headers = {"Authorization": f"Token {token_a}"}
    resp = requests.post(f"{BASE_URL}/profiles/{user_a['username']}/follow", headers=headers)

    # The API should reject the request; acceptable codes are 401 or 422
    assert resp.status_code in (401, 422), f"Self‑follow returned unexpected status {resp.status_code}"
    # Ensure the response does not contain a profile with following true
    if resp.status_code == 200:
        pytest.fail("Self‑follow succeeded unexpectedly")
    else:
        # If a JSON body is returned, it should not indicate a successful follow
        try:
            data = resp.json()
