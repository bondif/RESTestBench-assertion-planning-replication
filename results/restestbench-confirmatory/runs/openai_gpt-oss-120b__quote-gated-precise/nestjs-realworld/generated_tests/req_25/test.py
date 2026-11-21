import base64
import json

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _b64_decode(data: str) -> bytes:
    """Decode base64 string adding required padding."""
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def test_jwt_payload_generation_and_user_endpoint():
    # 1. Register a new user
    register_payload = {
        "user": {
            "username": "jwtuser1",
            "email": "jwtuser1@test.com",
            "password": "pass123",
        }
    }
    register_resp = requests.post(f"{BASE_URL}/users", json=register_payload)

    # Structural precondition: response must contain a JSON body with a 'user' object
    resp_json = register_resp.json()
    assert isinstance(resp_json, dict)
    assert "user" in resp_json
    user_obj = resp_json["user"]
    assert isinstance(user_obj, dict)
    assert "token" in user_obj

    token = user_obj["token"]
    assert isinstance(token, str)

    # 2. Decode the JWT payload (the middle segment)
    try:
        header_b64, payload_b64, signature_b64 = token.split(".")
    except ValueError:
        pytest.fail("Token does not have the expected three segments")

    payload_bytes = _b64_decode(payload_b64)
    payload = json.loads(payload_bytes.decode("utf-8"))
    # Structural precondition: payload must be a dict
    assert isinstance(payload, dict)

    # 3. Use the token to fetch the current user
    headers = {"Authorization": f"Token {token}"}
    user_resp = requests.get(f"{BASE_URL}/user", headers=headers)

    # Structural precondition: response must contain a JSON body with a 'user' object
    user_resp_json = user_resp.json()
    assert isinstance(user_resp_json, dict)
    assert "user" in user_resp_json
    fetched_user = user_resp_json["user"]
    assert isinstance(fetched_user, dict)

    # No further assertions are made, as the planned_assertions list is empty.
