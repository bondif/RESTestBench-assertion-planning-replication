import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_user_profile_update_and_retrieval():
    # ----------------------------------------------------------------------
    # 1. Register a new user
    # ----------------------------------------------------------------------
    register_payload = {
        "user": {
            "username": "profilebiouser1",
            "email": "profilebiouser1@test.com",
            "password": "pass123"
        }
    }
    reg_resp = requests.post(
        f"{BASE_URL}/users",
        json=register_payload,
        headers={"Content-Type": "application/json"}
    )
    assert reg_resp.status_code == 201, f"Unexpected status {reg_resp.status_code} on registration"
    reg_json = reg_resp.json()
    assert "user" in reg_json, "Response missing 'user' key"
    user_data = reg_json["user"]
    for field in ("email", "username", "token"):
        assert field in user_data, f"Registered user missing '{field}'"
    token = user_data["token"]
    assert isinstance(token, str) and token, "Token should be a non‑empty string"

    # ----------------------------------------------------------------------
    # 2. Update the user's profile (bio and image)
    # ----------------------------------------------------------------------
    update_payload = {
        "user": {
            "bio": "This is my bio text",
            "image": "https://example.com/avatar.jpg"
        }
    }
    upd_resp = requests.put(
        f"{BASE_URL}/user",
        json=update_payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Token {token}"
        }
    )
    assert upd_resp.status_code == 200, f"Unexpected status {upd_resp.status_code} on profile update"
    upd_json = upd_resp.json()
    # UnwrappedUserResponse schema: id, username, email, bio, image
    for field in ("username", "email", "bio", "image"):
        assert field in upd_json, f"Update response missing '{field}'"
    assert upd_json["bio"] == "This is my bio text", "Bio not updated correctly"
    assert upd_json["image"] == "https://example.com/avatar.jpg", "Image not updated correctly"
    assert upd_json["username"] == "profilebiouser1", "Username changed unexpectedly"

    # ----------------------------------------------------------------------
    # 3. Retrieve the profile via GET /profiles/{username}
    # ----------------------------------------------------------------------
    profile_resp = requests.get(
        f"{BASE_URL}/profiles/profilebiouser1",
        headers={"Accept": "application/json"}
    )
    assert profile_resp.status_code == 200, f"Unexpected status {profile_resp.status_code} on profile fetch"
    profile_json = profile_resp.json()
    assert "profile" in profile_json, "Response missing 'profile' key"
    profile = profile_json["profile"]
    # Verify required fields exist and have correct types/values
    assert profile.get("username") == "profilebiouser1", "Username mismatch in profile"
    assert profile.get("bio") == "This is my bio text", "Bio mismatch in profile"
    assert profile.get("image") == "https://example.com/avatar.jpg", "Image mismatch in profile"
    assert "following" in profile, "Profile missing 'following' field"
    assert isinstance(profile["following"], bool), "'following' should be a boolean"
