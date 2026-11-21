import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_unfollow_user():
    # Step 1: Create user1
    user1_data = {
        "user": {
            "username": "unfollower1",
            "email": "unfollower1@test.com",
            "password": "pass123"
        }
    }
    response = requests.post(f"{BASE_URL}/users", json=user1_data)
    assert response.status_code == 201, f"Expected 201 for user1 creation, got {response.status_code}: {response.text}"
    user1 = response.json()["user"]
    user1_token = user1["token"]
    user1_username = user1["username"]

    # Step 2: Create user2
    user2_data = {
        "user": {
            "username": "unfollowee1",
            "email": "unfollowee1@test.com",
            "password": "pass123"
        }
    }
    response = requests.post(f"{BASE_URL}/users", json=user2_data)
    assert response.status_code == 201, f"Expected 201 for user2 creation, got {response.status_code}: {response.text}"
    user2 = response.json()["user"]
    user2_token = user2["token"]
    user2_username = user2["username"]

    # Step 3: User1 follows user2
    follow_headers = {"Authorization": f"Token {user1_token}"}
    response = requests.post(f"{BASE_URL}/profiles/{user2_username}/follow", headers=follow_headers)
    assert response.status_code in [200, 201], f"Expected 200 or 201 for follow, got {response.status_code}: {response.text}"
    profile = response.json()["profile"]
    assert profile["following"] is True, f"Expected following to be True after follow, got {profile['following']}"

    # Step 4: User1 unfollows user2
    response = requests.delete(f"{BASE_URL}/profiles/{user2_username}/follow", headers=follow_headers)
    assert response.status_code == 200, f"Expected 200 for unfollow, got {response.status_code}: {response.text}"
    profile = response.json()["profile"]
    assert profile["following"] is False, f"Expected following to be False after unfollow, got {profile['following']}"

    # Step 5: GET profile of user2 using user1's token
    response = requests.get(f"{BASE_URL}/profiles/{user2_username}", headers=follow_headers)
    assert response.status_code == 200, f"Expected 200 for GET profile, got {response.status_code}: {response.text}"
    profile = response.json()["profile"]
    assert profile["following"] is False, f"Expected following to be False in GET profile, got {profile['following']}"

    # Step 6: Verify user1 cannot unfollow themselves (should return 400)
    response = requests.delete(f"{BASE_URL}/profiles/{user1_username}/follow", headers=follow_headers)
    assert response.status_code == 400, f"Expected 400 for self-unfollow, got {response.status_code}: {response.text}"
