import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the parsed JSON response."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Response missing 'user' key"
    user = data["user"]
    # Verify required fields
    for field in ("email", "username", "token", "bio", "image"):
        assert field in user, f"Registered user missing field '{field}'"
    assert isinstance(user["token"], str) and user["token"], "Token must be a non‑empty string"
    return user


def follow_user(follower_token: str, target_username: str) -> requests.Response:
    """Send a follow request."""
    headers = {"Authorization": f"Token {follower_token}"}
    return requests.post(f"{BASE_URL}/profiles/{target_username}/follow", headers=headers)


def get_profile(viewer_token: str, username: str) -> requests.Response:
    """Retrieve a profile."""
    headers = {"Authorization": f"Token {viewer_token}"}
    return requests.get(f"{BASE_URL}/profiles/{username}", headers=headers)


def test_follow_user_flow():
    # ------------------------------------------------------------------
    # 1. Create two users
    # ------------------------------------------------------------------
    user1 = register_user(
        username="follower1",
        email="follower1@test.com",
        password="pass123",
    )
    user2 = register_user(
        username="followee1",
        email="followee1@test.com",
        password="pass123",
    )

    token1 = user1["token"]

    # ------------------------------------------------------------------
    # 2. follower1 follows followee1
    # ------------------------------------------------------------------
    resp_follow = follow_user(token1, "followee1")
    assert resp_follow.status_code == 201, f"Follow request returned {resp_follow.status_code}: {resp_follow.text}"
    data_follow = resp_follow.json()
    assert "profile" in data_follow, "Follow response missing 'profile'"
    profile = data_follow["profile"]
    # Verify profile structure
    for field in ("username", "bio", "image", "following"):
        assert field in profile, f"Profile missing field '{field}'"
    assert profile["username"] == "followee1", "Profile username mismatch after follow"
    assert isinstance(profile["following"], bool), "'following' should be boolean"
    assert profile["following"] is True, "'following' should be true after follow"

    # ------------------------------------------------------------------
    # 3. GET the profile and verify following flag
    # ------------------------------------------------------------------
    resp_get = get_profile(token1, "followee1")
    assert resp_get.status_code == 200, f"Get profile returned {resp_get.status_code}: {resp_get.text}"
    data_get = resp_get.json()
    assert "profile" in data_get, "Get profile response missing 'profile'"
    profile_get = data_get["profile"]
    for field in ("username", "bio", "image", "following"):
        assert field in profile_get, f"Profile (GET) missing field '{field}'"
    assert profile_get["username"] == "followee1", "GET profile username mismatch"
    assert isinstance(profile_get["following"], bool), "'following' in GET profile should be boolean"
    assert profile_get["following"] is True, "'following' should be true in GET profile after follow"

    # ------------------------------------------------------------------
    # 4. Attempt to follow oneself – expect error 400 with appropriate message
    # ------------------------------------------------------------------
    resp_self = follow_user(token1, "follower1")
    assert resp_self.status_code == 400, f"Self‑follow should return 400, got {resp_self.status_code}: {resp_self.text}"
    err_data = resp_self.json()
    # The API returns a GenericErrorModel: { "errors": { "body": [ "..."] } }
    assert "errors" in err_data, "Error response missing 'errors' key"
    assert "body" in err_data["errors"], "Error response missing 'body' errors"
    body_errors = err_data["errors"]["body"]
    assert isinstance(body_errors, list) and body_errors, "Error body should be a non‑empty list"
    # At least one message should contain the phrase 'cannot be equal' (case‑insensitive)
    assert any("cannot be equal" in msg.lower() for msg in body_errors), (
        "Expected error message containing 'cannot be equal', got: " + str(body_errors)
    )
