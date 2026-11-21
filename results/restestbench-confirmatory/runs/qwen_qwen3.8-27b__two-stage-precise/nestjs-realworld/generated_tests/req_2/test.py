import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_follow_user_and_self_follow_error():
    # Create user1
    user1_payload = {
        "user": {
            "username": "follower1",
            "email": "follower1@test.com",
            "password": "pass123"
        }
    }
    resp1 = requests.post(f"{BASE_URL}/users", json=user1_payload)
    assert resp1.status_code == 201
    user1_token = resp1.json()["user"]["token"]

    # Create user2
    user2_payload = {
        "user": {
            "username": "followee1",
            "email": "followee1@test.com",
            "password": "pass123"
        }
    }
    resp2 = requests.post(f"{BASE_URL}/users", json=user2_payload)
    assert resp2.status_code == 201

    # Follow user2 using user1's token
    headers = {"Authorization": f"Token {user1_token}"}
    follow_resp = requests.post(f"{BASE_URL}/profiles/followee1/follow", headers=headers)
    assert follow_resp.status_code == 201
    follow_body = follow_resp.json()
    assert follow_body["profile"]["following"] is True
    assert follow_body["profile"]["username"] == "followee1"

    # GET profile of followee1 with user1's token
    get_profile_resp = requests.get(f"{BASE_URL}/profiles/followee1", headers=headers)
    assert get_profile_resp.status_code == 200
    get_profile_body = get_profile_resp.json()
    assert get_profile_body["profile"]["following"] is True

    # Attempt to follow self
    self_follow_resp = requests.post(f"{BASE_URL}/profiles/follower1/follow", headers=headers)
    assert self_follow_resp.status_code == 400
    self_follow_body = self_follow_resp.json()
    # Check that the error message contains 'cannot be equal'
    errors = self_follow_body.get("errors", {})
    body_errors = errors.get("body", [])
    assert any("cannot be equal" in err for err in body_errors)
