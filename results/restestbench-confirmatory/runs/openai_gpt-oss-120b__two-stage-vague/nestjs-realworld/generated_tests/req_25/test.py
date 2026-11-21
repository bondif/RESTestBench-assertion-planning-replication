```python
import base64
import json
import uuid

import pytest
import requests


BASE_URL = "http://localhost:3000/api"


def _decode_jwt_payload(token: str) -> dict:
    """
    Decode the payload part of a JWT without verifying the signature.
    """
    try:
        header, payload, signature = token.split(".")
    except ValueError:
        raise AssertionError("Token does not have the expected three parts")
    # Pad base64 string if necessary
    padding = "=" * (-len(payload) % 4)
    payload_bytes = base64.urlsafe_b64decode(payload + padding)
    return json.loads(payload_bytes)


@pytest.fixture(scope="module")
def user_credentials():
    """
    Generate a unique set of user credentials for the test run.
    """
    unique = uuid.uuid4().hex[:8]
    username = f"user_{unique}"
    email = f"{username}@example.com"
    password = "TestPass123!"
    return {"username": username, "email": email, "password": password}


def test_jwt_contains_correct_user_info(user_credentials):
    # ---------- Registration ----------
    reg_resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": user_credentials},
    )
    assert reg_resp.status_code in (200, 201), "registration request failed"

    reg_json = reg_resp.json()
    assert "user" in reg_json, "registration response missing 'user' key"
    assert "token" in reg_json["user"], "registration response missing JWT token"
    reg_token = reg_json["user"]["token"]
    assert reg_token, "registration token is empty"

    reg_payload = _decode_jwt_payload(reg_token)

    # Claim 1: token must contain the registered username
    assert (
        reg_payload.get("username") == user_credentials["username"]
    ), "JWT token username does not match registered username"

    # Claim 3 (part): token must include a user identifier
    assert "id" in reg_payload, "JWT token payload does not contain a user identifier 'id'"

    # ---------- Login ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": user_credentials["email"], "password": user_credentials["password"]}},
    )
    assert login_resp.status_code in (200, 201), "login request failed"

    login_json = login_resp.json()
    assert "user" in login_json, "login response missing 'user' key"
    assert "token" in login_json["user"], "login response missing JWT token"
    login_token = login_json["user"]["token"]
    assert login_token, "login token is empty"

    login_payload = _decode_jwt_payload(login_token)

    # Claim 2: token must contain the logged‑in username
    assert (
        login_payload.get("username") == user_credentials["username"]
    ), "JWT token username does not match logged‑in username"

    # Claim 3 (part): token must include a user identifier
    assert "id" in login_payload,
