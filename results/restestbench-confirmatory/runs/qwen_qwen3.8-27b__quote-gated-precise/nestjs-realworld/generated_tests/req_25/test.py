import base64
import json
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_jwt_payload_and_current_user():
    # Step 1: Create user1
    register_payload = {
        "user": {
            "username": "jwtuser1",
            "email": "jwtuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.text}"
    
    user_data = resp.json()["user"]
    user_id = user_data.get("id")
    token = user_data["token"]
    
    # Step 2: Decode JWT payload
    parts = token.split(".")
    assert len(parts) == 3, "JWT token should have 3 parts"
    
    payload_segment = parts[1]
    # Add padding if necessary
    padding = 4 - (len(payload_segment) % 4)
    if padding != 4:
        payload_segment += "=" * padding
    
    decoded_payload = base64.urlsafe_b64decode(payload_segment)
    payload = json.loads(decoded_payload)
    
    # Step 3: Verify payload contents
    # Assertion 1: id matches user's id
    assert payload.get("id") == user_id, f"JWT payload id {payload.get('id')} does not match user id {user_id}"
    
    # Assertion 2: username equals 'jwtuser1'
    assert payload.get("username") == "jwtuser1", f"JWT payload username {payload.get('username')} does not match 'jwtuser1'"
    
    # Assertion 3: email equals 'jwtuser1@test.com'
    assert payload.get("email") == "jwtuser1@test.com", f"JWT payload email {payload.get('email')} does not match 'jwtuser1@test.com'"
    
    # Step 4: Use token to GET /api/user
    headers = {"Authorization": f"Token {token}"}
    resp_user = requests.get(f"{BASE_URL}/user", headers=headers)
    assert resp_user.status_code == 200, f"Expected 200, got {resp_user.status_code}: {resp_user.text}"
    
    current_user = resp_user.json()["user"]
    
    # Assertion 4: Returned user matches created user
    assert current_user["username"] == "jwtuser1", f"Current user username {current_user['username']} does not match 'jwtuser1'"
    assert current_user["email"] == "jwtuser1@test.com", f"Current user email {current_user['email']} does not match 'jwtuser1@test.com'"
    assert current_user["id"] == user_id, f"Current user id {current_user['id']} does not match created user id {user_id}"
