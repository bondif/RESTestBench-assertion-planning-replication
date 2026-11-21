import pytest
import requests
import base64
import json
import time
import uuid


def test_jwt_payload_generation():
    """
    Test that the JWT token generated during user creation contains the correct payload
    with id, username, and email matching the created user.
    """
    base_url = "http://localhost:3000/api"
    
    # Generate unique username and email to avoid conflicts
    unique_suffix = str(uuid.uuid4())[:8]
    username = f"jwtuser1_{unique_suffix}"
    email = f"jwtuser1_{unique_suffix}@test.com"
    password = "pass123"
    
    # Step 1: Create user
    create_user_url = f"{base_url}/users"
    create_user_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    
    response = requests.post(create_user_url, json=create_user_payload)
    assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.text}"
    
    user_data = response.json()
    assert "user" in user_data, "Response should contain 'user' key"
    
    user = user_data["user"]
    assert "id" in user, "User response should contain 'id'"
    assert "token" in user, "User response should contain 'token'"
    assert user["username"] == username, f"Expected username '{username}', got '{user['username']}'"
    assert user["email"] == email, f"Expected email '{email}', got '{user['email']}'"
    
    user_id = user["id"]
    token = user["token"]
    
    # Step 2: Decode JWT token payload
    # JWT format: header.payload.signature
    parts = token.split(".")
    assert len(parts) == 3, f"JWT token should have 3 parts, got {len(parts)}"
    
    # Base64 decode the payload (middle segment)
    # Add padding if necessary
    payload_b64 = parts[1]
    # Add padding
    padding = 4 - (len(payload_b64) % 4)
    if padding != 4:
        payload_b64 += "=" * padding
    
    payload_bytes = base64.urlsafe_b64decode(payload_b64)
    payload = json.loads(payload_bytes)
    
    # Step 3: Verify JWT payload contains correct values
    assert "id" in payload, f"JWT payload should contain 'id', got keys: {list(payload.keys())}"
    assert "username" in payload, f"JWT payload should contain 'username', got keys: {list(payload.keys())}"
    assert "email" in payload, f"JWT payload should contain 'email', got keys: {list(payload.keys())}"
    
    # Verify id matches user's id
    assert payload["id"] == user_id, f"JWT payload id {payload['id']} does not match user id {user_id}"
    
    # Verify username matches
    assert payload["username"] == username, f"JWT payload username '{payload['username']}' does not match '{username}'"
    
    # Verify email matches
    assert payload["email"] == email, f"JWT payload email '{payload['email']}' does not match '{email}'"
    
    # Step 4: Use the token to GET /api/user and verify the returned user matches
    get_user_url = f"{base_url}/user"
    headers = {
        "Authorization": f"Token {token}"
    }
    
    response = requests.get(get_user_url, headers=headers)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    
    user_response = response.json()
    assert "user" in user_response, "Response should contain 'user' key"
    
    returned_user = user_response["user"]
    
    # Verify the returned user matches the created user
    assert returned_user["id"] == user_id, f"Returned user id {returned_user['id']} does not match {user_id}"
    assert returned_user["username"] == username, f"Returned username '{returned_user['username']}' does not match '{username}'"
    assert returned_user["email"] == email, f"Returned email '{returned_user['email']}' does not match '{email}'"
    
    # Verify the token in the response is the same or valid
    assert "token" in returned_user, "Returned user should contain 'token'"
