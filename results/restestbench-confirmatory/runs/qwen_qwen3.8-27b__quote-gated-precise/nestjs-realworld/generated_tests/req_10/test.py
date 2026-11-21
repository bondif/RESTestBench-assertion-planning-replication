import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_unfollow_flow():
    # Create user1
    resp1 = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": "unfollower1",
                "email": "unfollower1@test.com",
                "password": "pass123"
            }
        }
    )
    assert resp1.status_code == 201
    user1_data = resp1.json()["user"]
    token1 = user1_data["token"]

    # Create user2
    resp2 = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": "unfollowee1",
                "email": "unfollowee1@test.com",
                "password": "pass123"
            }
        }
    )
    assert resp2.status_code == 201
    user2_data = resp2.json()["user"]
    token2 = user2_data["token"]

    # User1 follows user2
    follow_resp = requests.post(
        f"{BASE_URL}/profiles/unfollowee1/follow",
        headers={"Authorization": f"Token {token1}"}
    )
    assert follow_resp.status_code in [200, 201]
    profile_after_follow = follow_resp.json()["profile"]
    assert profile_after_follow["following"] is True

    # User1 unfollows user2
    unfollow_resp = requests.delete(
        f"{BASE_URL}/profiles/unfollowee1/follow",
        headers={"Authorization": f"Token {token1}"}
    )
    assert unfollow_resp.status_code == 200
    profile_after_unfollow = unfollow_resp.json()["profile"]
    assert profile_after_unfollow["following"] is False

    # GET profile of user2 using user1's token
    get_profile_resp = requests.get(
        f"{BASE_URL}/profiles/unfollowee1",
        headers={"Authorization": f"Token {token1}"}
    )
    assert get_profile_resp.status_code == 200
    profile_from_get = get_profile_resp.json()["profile"]
    assert profile_from_get["following"] is False

    # User1 cannot unfollow themselves
    self_unfollow_resp = requests.delete(
        f"{BASE_URL}/profiles/unfollower1/follow",
        headers={"Authorization": f"Token {token1}"}
    )
    assert self_unfollow_resp.status_code == 400
