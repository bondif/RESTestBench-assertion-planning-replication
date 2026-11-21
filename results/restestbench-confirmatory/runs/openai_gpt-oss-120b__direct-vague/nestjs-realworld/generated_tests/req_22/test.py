import uuid

import pytest
import requests


BASE_URL = "http://localhost:3000/api"


def test_profile_bio_and_image():
    # ---------- 1. Register a new user ----------
    username = f"user_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    password = "TestPass123!"

    register_resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert register_resp.status_code in (200, 201), f"Unexpected status {register_resp.status_code}"
    reg_json = register_resp.json()
    assert "user" in reg_json, "Response missing 'user' key"
    assert reg_json["user"]["username"] == username, "Registered username mismatch"

    # ---------- 2. Log in to obtain a token ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert login_resp.status_code in (200, 201), f"Unexpected status {login_resp.status_code}"
    login_json = login_resp.json()
    assert "user" in login_json, "Login response missing 'user' key"
    token = login_json["user"].get("token")
    assert isinstance(token, str) and token, "Token not present in login response"

    # ---------- 3. Update user with bio and image ----------
    bio = "This is a test bio."
    image = "https://example.com/avatar.png"
    update_resp = requests.put(
        f"{BASE_URL}/user",
        headers={"Authorization": f"Token {token}"},
        json={"user": {"bio": bio, "image": image}},
    )
    assert update_resp.status_code == 200, f"Unexpected status {update_resp.status_code}"
    update_json = update_resp.json()
    # UnwrappedUserResponse does not wrap the user, but contains fields directly
    assert update_json.get("bio") == bio, "Bio not updated correctly"
    assert update_json.get("image") == image, "Image not updated correctly"

    # ---------- 4. Retrieve the profile ----------
    profile_resp = requests.get(f"{BASE_URL}/profiles/{username}")
    assert profile_resp.status_code == 200, f"Unexpected status {profile_resp.status_code}"
    profile_json = profile_resp.json()
    assert "profile" in profile_json, "Response missing 'profile' key"
    profile = profile_json["profile"]

    # Verify required fields exist
    for field in ("username", "bio", "image", "following"):
        assert field in profile, f"Profile missing '{field}' field"

    # Verify values
    assert profile["username"] == username, "Profile username mismatch"
    assert profile["bio"] == bio, "Profile bio mismatch"
    assert profile["image"] == image, "Profile image mismatch"
    assert isinstance(profile["following"], bool), "'following' is not a boolean"
    assert profile["following"] is False, "New user should not be following themselves"

    # Verify data types
    assert isinstance(profile["username"], str), "Username is not a string"
    assert isinstance(profile["bio"], str), "Bio is not a string"
    assert isinstance(profile["image"], str), "Image is not a string"
