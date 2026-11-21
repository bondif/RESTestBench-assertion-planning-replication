import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"Register failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Missing 'user' key in register response"
    return data["user"]


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data and "token" in data["user"], "Missing token in login response"
    return data["user"]["token"]


def _update_user(token: str, payload: dict) -> dict:
    headers = {"Authorization": f"Token {token}"}
    resp = requests.put(
        f"{BASE_URL}/user",
        json={"user": payload},
        headers=headers,
    )
    assert resp.status_code == 200, f"Update failed: {resp.text}"
    data = resp.json()
    # UnwrappedUserResponse schema
    for field in ("id", "username", "email", "bio", "image"):
        assert field in data, f"Missing field '{field}' in update response"
    return data


def _get_current_user(token: str) -> dict:
    headers = {"Authorization": f"Token {token}"}
    resp = requests.get(f"{BASE_URL}/user", headers=headers)
    assert resp.status_code == 200, f"Get current user failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Missing 'user' key in get current user response"
    return data["user"]


def test_user_profile_update():
    # ----- Arrange: create a unique user -----
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"{username}@example.com"
    password = "Password123!"

    # Register
    user_info = _register_user(username, email, password)
    assert user_info["username"] == username
    assert user_info["email"] == email
    assert isinstance(user_info.get("token", ""), str) and user_info["token"]

    # Login to obtain fresh token
    token = _login_user(email, password)
    assert isinstance(token, str) and token

    # ----- Act: update user profile -----
    new_email = f"{username}_new@example.com"
    new_bio = "This is a new bio for testing."
    new_image = "http://example.com/avatar.png"

    updated_data = _update_user(
        token,
        {
            "email": new_email,
            "bio": new_bio,
            "image": new_image,
        },
    )

    # ----- Assert: response reflects updates -----
    assert updated_data["email"] == new_email
    assert updated_data["bio"] == new_bio
    assert updated_data["image"] == new_image
    # username and id must stay unchanged
    assert updated_data["username"] == username
    assert isinstance(updated_data["id"], int)

    # ----- Verify persistence via GET /user -----
    current_user = _get_current_user(token)
    assert current_user["email"] == new_email
    assert current_user["bio"] == new_bio
    assert current_user["image"] == new_image
    assert current_user["username"] == username
    assert isinstance(current_user["token"], str) and current_user["token"]
