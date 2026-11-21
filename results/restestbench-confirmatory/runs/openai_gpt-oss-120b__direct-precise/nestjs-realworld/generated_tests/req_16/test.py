```python
import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _create_user(username: str, email: str, password: str) -> None:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"User creation failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Response missing 'user' key"
    user = data["user"]
    for field in ("username", "email", "token", "bio", "image"):
        assert field in user, f"Created user missing field '{field}'"


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Login response missing 'user' key"
    token = data["user"].get("token")
    assert isinstance(token, str) and token, "Token not present in login response"
    return token


def _get_profile(token: str, username: str) -> dict:
    headers = {"Authorization": f"Token {token}"} if token else {}
    resp = requests.get(f"{BASE_URL}/profiles/{username}", headers=headers)
    assert resp.status_code == 200, f"Get profile failed: {resp.text}"
    data = resp.json()
    assert "profile" in data, "Profile response missing 'profile' key"
    profile = data["profile"]
    for field in ("username", "bio", "image", "following"):
        assert field in profile, f"Profile missing field '{field}'"
    assert isinstance(profile["following"], bool), "'following' is not a boolean"
    return profile


def _follow_user(token: str, username: str) -> dict:
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/profiles/{username}/follow", headers=headers)
    assert resp.status_code in (200, 201), f"Follow failed: {resp.text}"
    data = resp.json()
    assert "profile" in data, "Follow response missing 'profile' key"
    profile = data["profile"]
    assert isinstance(profile["following"], bool), "'following' is not a boolean after follow"
    return profile


def _unfollow_user(token: str, username: str) -> dict:
    headers = {"Authorization": f"Token {token}"}
    resp = requests.delete(f"{BASE_URL}/profiles/{username}/follow", headers=headers)
    assert resp.status_code == 200, f"Unfollow failed: {resp.text}"
    data = resp.json()
    assert "profile" in data, "Unfollow response missing 'profile' key"
    profile = data["profile"]
    assert isinstance(profile["following"], bool), "'following' is not a boolean after unfollow"
    return profile


def test_profile_follow_unfollow_flow():
    # Test data
    user1 = {"username": "profileviewer1", "email": "profileviewer1@test.com", "password": "pass123"}
    user2 = {"username": "profiletarget1", "email": "profiletarget1@test.com", "password": "pass123"}

    # Create both users
    _create_user(**user1)
    _create_user(**user2)

    # Login as user1 and obtain token
    token_user1 = _login_user(user1["email"], user1["password"])

    # Initial profile lookup – should not be following
    profile = _get_profile(token_user1, user2["username"])
    assert profile["username"] == user2["username"]
    assert profile["following"] is False

    # Follow user2
    profile = _
