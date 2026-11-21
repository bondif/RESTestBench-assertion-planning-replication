import pytest
import requests


BASE_URL = "http://localhost:3000/api"


def test_follow_user_and_self_follow():
    # Step 1: Create user1 (follower1)
    user1_data = {
        "user": {
            "username": "follower1",
            "email": "follower1@test.com",
            "password": "pass123"
        }
    }
    resp1 = requests.post(f"{BASE_URL}/users", json=user1_data)
    assert resp1.status_code == 201, f"Expected 201 for user1 creation, got {resp1.status_code}: {resp1.text}"
    user1_token = resp1.json()["user"]["token"]

    # Step 2: Create user2 (followee1)
    user2_data = {
        "user": {
            "username": "followee1",
            "email": "followee1@test.com",
            "password": "pass123"
        }
    }
    resp2 = requests.post(f"{BASE_URL}/users", json=user2_data)
    assert resp2.status_code == 201, f"Expected 201 for user2 creation, got {resp2.status_code}: {resp2.text}"
    user2_token = resp2.json()["user"]["token"]

    # Step 3: Using user1's token, follow user2
    headers = {"Authorization": f"Token {user1_token}"}
    follow_resp = requests.post(f"{BASE_URL}/profiles/followee1/follow", headers=headers)
    assert follow_resp.status_code == 201, f"Expected 201 for follow, got {follow_resp.status_code}: {follow_resp.text}"
    
    follow_body = follow_resp.json()
    assert "profile" in follow_body, f"Response body missing 'profile' key: {follow_body}"
    profile = follow_body["profile"]
    assert profile["following"] is True, f"Expected 'following' to be True, got {profile['following']}"
    assert profile["username"] == "followee1", f"Expected username 'followee1', got {profile['username']}"

    # Step 4: GET the profile /api/profiles/followee1 with user1's token
    get_profile_resp = requests.get(f"{BASE_URL}/profiles/followee1", headers=headers)
    assert get_profile_resp.status_code == 200, f"Expected 200 for GET profile, got {get_profile_resp.status_code}: {get_profile_resp.text}"
    
    get_profile_body = get_profile_resp.json()
    assert "profile" in get_profile_body, f"Response body missing 'profile' key: {get_profile_body}"
    assert get_profile_body["profile"]["following"] is True, f"Expected 'following' to be True in GET profile, got {get_profile_body['profile']['following']}"

    # Step 5: Using user1's token, attempt to follow themselves
    self_follow_resp = requests.post(f"{BASE_URL}/profiles/follower1/follow", headers=headers)
    assert self_follow_resp.status_code == 400, f"Expected 400 for self-follow, got {self_follow_resp.status_code}: {self_follow_resp.text}"
    
    # Verify the error message contains 'cannot be equal'
    error_body = self_follow_resp.json()
    # The error structure is {"errors": {"body": ["..."]}}
    assert "errors" in error_body, f"Response body missing 'errors' key: {error_body}"
    errors = error_body["errors"]
    assert "body" in errors, f"Errors missing 'body' key: {errors}"
    body_errors = errors["body"]
    assert isinstance(body_errors, list), f"Expected 'body' errors to be a list, got {type(body_errors)}"
    assert len(body_errors) > 0, "Expected at least one error message in body errors"
    # Check that at least one error message contains 'cannot be equal'
    found_message = False
    for msg in body_errors:
        if "cannot be equal" in msg.lower():
            found_message = True
            break
    assert found_message, f"Expected error message containing 'cannot be equal', got: {body_errors}"
