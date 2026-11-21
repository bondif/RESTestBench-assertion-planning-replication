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
    user1_data = resp1.json()["user"]
    token1 = user1_data["token"]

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
    user2_data = resp2.json()["user"]

    # Follow user2 using user1's token
    headers = {"Authorization": f"Token {token1}"}
    follow_resp = requests.post(f"{BASE_URL}/profiles/followee1/follow", headers=headers)
    
    # Assertion 1: The response status for following user2 is 201.
    assert follow_resp.status_code == 201
    
    profile = follow_resp.json()["profile"]
    
    # Assertion 2: The response body profile has 'following' equal to true.
    assert profile["following"] is True
    
    # Assertion 3: The response body profile has 'username' equal to 'followee1'.
    assert profile["username"] == "followee1"

    # GET the profile /api/profiles/followee1 with user1's token
    get_profile_resp = requests.get(f"{BASE_URL}/profiles/followee1", headers=headers)
    assert get_profile_resp.status_code == 200
    get_profile_data = get_profile_resp.json()["profile"]
    
    # Assertion 4: GETting the profile /api/profiles/followee1 with user1's token returns 'following' as true.
    assert get_profile_data["following"] is True

    # Attempt to follow themselves using user1's token
    self_follow_resp = requests.post(f"{BASE_URL}/profiles/follower1/follow", headers=headers)
    
    # Assertion 5: Attempting to follow themselves returns status 400.
    assert self_follow_resp.status_code == 400
    
    # Assertion 6: The error message contains 'cannot be equal'.
    error_body = self_follow_resp.json()
    # The error structure is typically {"errors": {"body": ["message"]}}
    # We need to check if the message is in the errors.
    errors = error_body.get("errors", {})
    body_errors = errors.get("body", [])
    assert any("cannot be equal" in str(err) for err in body_errors)
