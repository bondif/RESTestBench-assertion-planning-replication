import base64
import json
import uuid
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def decode_jwt_payload(token: str) -> dict:
    """Decode the payload part of a JWT token without verification."""
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Invalid JWT format")
    payload_part = parts[1]
    # Add padding if necessary
    padding = 4 - (len(payload_part) % 4)
    if padding != 4:
        payload_part += "=" * padding
    decoded = base64.urlsafe_b64decode(payload_part)
    return json.loads(decoded)


def test_jwt_token_contains_correct_user_id_and_username():
    """
    Verify JWT token contains correct user ID and username in payload
    for both registration and login endpoints.
    """
    # Generate unique identifiers
    unique_id = str(uuid.uuid4())[:8]
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"

    # Step 1: Register a new user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    
    register_response = requests.post(
        f"{BASE_URL}/users",
        json=register_payload,
        headers={"Content-Type": "application/json"}
    )
    
    # Structural precondition: registration should succeed
    assert register_response.status_code == 201, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    register_data = register_response.json()
    assert "user" in register_data, "Registration response missing 'user' field"
    
    registered_user = register_data["user"]
    assert "token" in registered_user, "Registered user missing 'token' field"
    assert "username" in registered_user, "Registered user missing 'username' field"
    
    # Get the user ID from the registered user (if available) or from the token
    registered_token = registered_user["token"]
    registered_username = registered_user["username"]
    
    # Decode the JWT payload from registration
    reg_payload = decode_jwt_payload(registered_token)
    
    # Assertion 1: JWT from registration contains correct username
    assert reg_payload.get("username") == registered_username, \
        f"JWT username mismatch: expected {registered_username}, got {reg_payload.get('username')}"
    
    # Assertion 2: JWT from registration contains correct user ID
    # The user ID might be in the payload as 'id' or similar
    if "id" in registered_user:
        expected_user_id = registered_user["id"]
        assert reg_payload.get("id") == expected_user_id, \
            f"JWT user ID mismatch: expected {expected_user_id}, got {reg_payload.get('id')}"
    else:
        # If no explicit ID in response, check that the payload has an id field
        assert "id" in reg_payload, "JWT payload missing 'id' field"

    # Step 2: Login with the same user
    login_payload = {
        "user": {
            "email": email,
            "password": password
        }
    }
    
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload,
        headers={"Content-Type": "application/json"}
    )
    
    # Structural precondition: login should succeed
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    login_data = login_response.json()
    assert "user" in login_data, "Login response missing 'user' field"
    
    logged_in_user = login_data["user"]
    assert "token" in logged_in_user, "Logged in user missing 'token' field"
    assert "username" in logged_in_user, "Logged in user missing 'username' field"
    
    login_token = logged_in_user["token"]
    login_username = logged_in_user["username"]
    
    # Decode the JWT payload from login
    login_payload_decoded = decode_jwt_payload(login_token)
    
    # Assertion 3: JWT from login contains correct username
    assert login_payload_decoded.get("username") == login_username, \
        f"JWT username mismatch: expected {login_username}, got {login_payload_decoded.get('username')}"
    
    # Assertion 4: JWT from login contains correct user ID
    if "id" in logged_in_user:
        expected_user_id = logged_in_user["id"]
        assert login_payload_decoded.get("id") == expected_user_id, \
            f"JWT user ID mismatch: expected {expected_user_id}, got {login_payload_decoded.get('id')}"
    else:
        # If no explicit ID in response, check that the payload has an id field
        assert "id" in login_payload_decoded, "JWT payload missing 'id' field"
    
    # Verify consistency between registration and login tokens
    assert login_username == registered_username, "Username mismatch between registration and login"
