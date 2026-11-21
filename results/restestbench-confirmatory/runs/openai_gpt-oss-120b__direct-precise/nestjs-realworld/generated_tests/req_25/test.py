```python
import base64
import json

import pytest
import requests


BASE_URL = "http://localhost:3000/api"
CREATE_USER_URL = f"{BASE_URL}/users"
GET_CURRENT_USER_URL = f"{BASE_URL}/user"

USERNAME = "jwtuser1"
EMAIL = "jwtuser1@test.com"
PASSWORD = "pass123"


def _b64url_decode(data: str) -> bytes:
    """Decode base64url string adding required padding."""
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def test_jwt_payload_and_user_endpoint():
    # ------------------------------------------------------------------
    # 1. Register a new user
    # ------------------------------------------------------------------
    payload = {
        "user": {
            "username": USERNAME,
            "email": EMAIL,
            "password": PASSWORD,
        }
    }
    resp = requests.post(CREATE_USER_URL, json=payload)
    assert resp.status_code == 201, f"Unexpected status code on user creation: {resp.status_code}"
    resp_json = resp.json()
    assert isinstance(resp_json, dict), "Response is not a JSON object"
    assert "user" in resp_json, "Response JSON missing 'user' key"
    user_data = resp_json["user"]
    assert isinstance(user_data, dict), "'user' field is not an object"

    # Required fields in the user object
    for field in ("email", "username", "token", "bio", "image"):
        assert field in user_data, f"User object missing required field '{field}'"

    assert user_data["email"] == EMAIL, "Email in response does not match"
    assert user_data["username"] == USERNAME, "Username in response does not match"
    token = user_data["token"]
    assert isinstance(token, str) and token.count(".") == 2, "Token does not appear to be a JWT"

    # ------------------------------------------------------------------
    # 2. Decode JWT payload and verify its contents
    # ------------------------------------------------------------------
    header_b64, payload_b64, signature_b64 = token.split(".")
    decoded_payload_bytes = _b64url_decode(payload_b64)
    try:
        decoded_payload = json.loads(decoded_payload_bytes.decode("utf-8"))
    except Exception as exc:
        pytest.fail(f"Failed to decode JWT payload as JSON: {exc}")

    assert isinstance(decoded_payload, dict), "Decoded JWT payload is not a JSON object"
    # Expected fields in the payload
    for field in ("id", "username", "email"):
        assert field in decoded_payload, f"JWT payload missing required field '{field}'"

    # Verify values
    assert decoded_payload["username"] == USERNAME, "JWT payload username mismatch"
    assert decoded_payload["email"] == EMAIL, "JWT payload email mismatch"
    user_id = decoded_payload["id"]
    assert isinstance(user_id, int) and user_id > 0, "JWT payload 'id' is not a positive integer"

    # ------------------------------------------------------------------
    # 3. Use the token to fetch the current user
    # ------------------------------------------------------------------
    headers = {"Authorization": f"Token {token}"}
    resp = requests.get(GET_CURRENT_USER_URL, headers=headers)
    assert resp.status_code == 200, f"Unexpected status code when fetching current user: {resp.status_code}"
    resp_json = resp.json()
    assert isinstance(resp_json, dict), "Current user response is not a JSON object"
    assert "user" in resp_json, "Current user response missing 'user' key"
    current_user = resp_json["user"]
    assert isinstance(current_user, dict), "'user' field in current user response is not an object"

    # Verify that the returned user matches the created one
    assert current_user["username"] == USERNAME, "Current user username mismatch"
    assert current_user["email"] == EMAIL, "Current user email mismatch"
    assert current_user["
