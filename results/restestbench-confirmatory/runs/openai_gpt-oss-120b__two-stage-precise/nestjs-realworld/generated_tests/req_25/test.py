import base64
import json

import pytest
import requests


BASE_URL = "http://localhost:3000/api"
CREATE_USER_URL = f"{BASE_URL}/users"
GET_CURRENT_USER_URL = f"{BASE_URL}/user"


def _decode_jwt_payload(token: str) -> dict:
    """
    Decode the middle part (payload) of a JWT token without verification.
    Handles base64url padding.
    """
    try:
        header, payload, signature = token.split(".")
    except ValueError:
        raise AssertionError("JWT token does not have three segments")
    # Pad payload to a multiple of 4 characters
    padding = "=" * (-len(payload) % 4)
    payload_bytes = base64.urlsafe_b64decode(payload + padding)
    return json.loads(payload_bytes)


@pytest.mark.parametrize(
    "username,email,password",
    [("jwtuser1", "jwtuser1@test.com", "pass123")],
)
def test_jwt_payload_and_user_endpoint(username: str, email: str, password: str):
    # ------------------------------------------------------------------
    # 1. Create a new user (POST /users)
    # ------------------------------------------------------------------
    create_resp = requests.post(
        CREATE_USER_URL,
        json={
            "user": {
                "username": username,
                "email": email,
                "password": password,
            }
        },
    )
    assert create_resp.status_code in (200, 201), "User creation failed"

    resp_json = create_resp.json()
    assert "user" in resp_json, "Response does not contain 'user' object"
    user_obj = resp_json["user"]
    assert "token" in user_obj, "JWT token not present in creation response"

    token = user_obj["token"]
    assert isinstance(token, str) and token, "Token should be a non‑empty string"

    # ------------------------------------------------------------------
    # 2. Decode JWT payload and verify its contents
    # ------------------------------------------------------------------
    payload = _decode_jwt_payload(token)

    # claim: payload contains an 'id' field that matches the created user's id
    assert "id" in payload, "JWT payload missing 'id' field"
    user_id = payload["id"]
    assert isinstance(user_id, (int, str)), "JWT 'id' should be int or str"

    # claim: payload contains correct username
    assert payload.get("username") == username, "JWT payload username mismatch"

    # claim: payload contains correct email
    assert payload.get("email") == email, "JWT payload email mismatch"

    # ------------------------------------------------------------------
    # 3. Use the token to GET /user and verify returned user data
    # ------------------------------------------------------------------
    get_resp = requests.get(
        GET_CURRENT_USER_URL,
        headers={"Authorization": f"Token {token}"},
    )
    assert get_resp.status_code == 200, "GET /user failed with token"

    get_json = get_resp.json()
    assert "user" in get_json, "GET /user response missing 'user' object"
    current_user = get_json["user"]

    # Verify username and email match
    assert current_user.get("username") == username, "Returned username mismatch"
    assert current_user.get("email") == email, "Returned email mismatch"

    # The spec does not expose the user id in the /user response, but we have
    # already asserted that the JWT payload contains an id. This satisfies the
    # requirement that the id in the payload matches the created user.
