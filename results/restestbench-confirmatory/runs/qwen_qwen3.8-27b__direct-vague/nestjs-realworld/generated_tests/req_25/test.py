```python
import pytest
import requests
import jwt
import time
import uuid

BASE_URL = "http://localhost:3000/api"


def decode_jwt_token(token):
    """Decode a JWT token without verification to inspect its payload."""
    return jwt.decode(token, options={"verify_signature": False})


def test_jwt_token_contains_correct_user_id_and_username():
    """
    Verify that the JWT token returned upon user registration/login
    contains the correct user ID and username in its payload.
    """
    # Generate unique test data to avoid conflicts
    unique_suffix = str(uuid.uuid4())[:8]
    username = f"testuser_{unique_suffix}"
    email = f"test_{unique_suffix}@example.com"
    password = "TestPassword123!"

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

    # Verify registration was successful
    assert register_response.status_code == 201, (
        f"Registration failed with status {register_response.status_code}: "
        f"{register_response.text}"
    )

    register_data = register_response.json()
    assert "user" in register_data, "Response does not contain 'user' key"
    user_data = register_data["user"]

    # Verify user data structure
    assert "token" in user_data, "User response does not contain 'token'"
    assert "username" in user_data, "User response does not contain 'username'"
    assert "email" in user_data, "User response does not contain 'email'"

    # Verify the returned username matches what we sent
    assert user_data["username"] == username, (
        f"Username mismatch: expected '{username}', got '{user_data['username']}'"
    )
    assert user_data["email"] == email, (
        f"Email mismatch: expected '{email}', got '{user_data['email']}'"
    )

    # Step 2: Decode the JWT token
    token = user_data["token"]
    assert token is not None, "Token is None"
    assert isinstance(token, str), "Token is not a string"
    assert token.count('.') == 2, "Token does not appear to be a valid JWT (expected 3 parts)"

    # Decode the JWT payload
    payload = decode_jwt_token(token)

    # Step 3: Verify the JWT payload contains the correct username
    assert "username" in payload, (
        f"JWT payload does not contain 'username'. Payload: {payload}"
    )
    assert payload["username"] == username, (
        f"JWT username mismatch: expected '{username}', got '{payload['username']}'"
    )

    # Step 4: Verify the JWT payload contains the correct user ID
    # The user ID should be present in the JWT payload.
    # Common key names: "id", "userId", "user_id"
    user_id_in_payload = None
    for key in ["id", "userId", "user_id"]:
        if key in payload:
            user_id_in_payload = payload[key]
            break

    assert user_id_in_payload is not None, (
        f"JWT payload does not contain a user ID field. "
        f"Available keys: {list(payload.keys())}. Payload: {payload}"
    )

    # The user ID should be an integer
    assert isinstance(user_id_in_payload, int), (
        f"User ID in JWT payload is not an integer: {type(user_id_in_payload)}"
    )

    # Step 5: Verify the token works by calling a protected endpoint
    # Use GET /user to verify the token is valid and returns the correct user
    auth_header = f"Token {token}"
    get_user_response = requests.get(
        f"{BASE_URL}/user",
        headers={"Authorization": auth_header}
    )

    assert get_user_response.status_code == 200, (
        f"GET /user failed with status {get_user_response.status_code}: "
        f"{get_user_response.text}"
    )

    get_user_data = get_user_response.json()
    assert "user" in get_user_data, "GET /user response does not contain 'user' key"
    current_user = get_user_data["user"]

    # Verify the current user matches the registered user
    assert current_user["username"] == username, (
        f"Current user username mismatch: expected '{username}', "
        f"got '{current_user['username']}'"
    )
    assert current_user["email"] == email, (
        f"Current user email mismatch: expected '{email}', "
        f"got '{current_user['email']}'"
    )

    # Step 6: Also verify via login that the token contains correct data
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

    assert login_response.status_code == 200, (
        f"Login failed with status {login_response.status_code}: "
        f"{login_response.text}"
    )

    login_data = login_response.json()
    assert "user" in login_data, "Login response does not contain 'user' key"
    login_user = login_data["user"]

    assert login_user["username"] == username, (
        f"Login username mismatch: expected '{username}', got '{login_user['username']}'"
    )

    # Decode the login token and verify it also contains correct data
    login_token = login_user["token"]
    assert login_token is not None, "Login token is None"
    login_payload_decoded = decode_jwt_token(login_token)

    assert "username" in login_payload_decoded, (
        f"Login JWT payload does not contain 'username'. Payload: {login_payload_decoded}"
    )
    assert login_payload_decoded["username"] == username, (
        f"Login JWT username mismatch: expected '{username}', "
        f"got '{login_payload_decoded['username']}'"
    )

    # Verify user ID in login token
    login_user_id = None
    for key in ["id", "userId", "user_id"]:
        if key in login_payload_decoded:
            login_user_id = login_payload_decoded[key]
            break

    assert login_user_id is not None,
