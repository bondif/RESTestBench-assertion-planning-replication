import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_profile_data_retrieval():
    # Step 1: Create user1
    create_user_payload = {
        "user": {
            "username": "profilebiouser1",
            "email": "profilebiouser1@test.com",
            "password": "pass123"
        }
    }
    create_resp = requests.post(f"{BASE_URL}/users", json=create_user_payload)
    assert create_resp.status_code == 201, f"Failed to create user: {create_resp.text}"
    user_data = create_resp.json()["user"]
    token = user_data["token"]

    # Step 2: Update user1's profile with bio and image
    update_user_payload = {
        "user": {
            "bio": "This is my bio text",
            "image": "https://example.com/avatar.jpg"
        }
    }
    headers = {"Authorization": f"Token {token}"}
    update_resp = requests.put(f"{BASE_URL}/user", json=update_user_payload, headers=headers)
    assert update_resp.status_code == 200, f"Failed to update user: {update_resp.text}"

    # Step 3: GET /api/profiles/profilebiouser1
    profile_resp = requests.get(f"{BASE_URL}/profiles/profilebiouser1")
    assert profile_resp.status_code == 200, f"Failed to get profile: {profile_resp.text}"
    profile = profile_resp.json()["profile"]

    # Assertions based on planned_assertions
    assert profile["username"] == "profilebiouser1", "Profile username mismatch"
    assert profile["bio"] == "This is my bio text", "Profile bio mismatch"
    assert profile["image"] == "https://example.com/avatar.jpg", "Profile image mismatch"
