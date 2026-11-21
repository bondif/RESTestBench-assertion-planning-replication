import re
import uuid
import random
import string

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def _random_password() -> str:
    # password must be 8-40 characters
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(12))


def _is_valid_uuid(val: str) -> bool:
    try:
        uuid.UUID(val)
        return True
    except Exception:
        return False


def test_register_login_and_retrieve_user():
    # ------------------------------------------------------------------
    # 1. Generate test credentials
    # ------------------------------------------------------------------
    email = _random_email()
    password = _random_password()

    # ------------------------------------------------------------------
    # 2. Register the user (public signup endpoint)
    # ------------------------------------------------------------------
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        # full_name is optional; omit it
    }
    reg_resp = requests.post(register_url, json=register_payload, timeout=10)
    assert reg_resp.status_code == 200, f"Register failed: {reg_resp.text}"
    reg_json = reg_resp.json()
    assert isinstance(reg_json, dict), "Register response is not a JSON object"
    assert "id" in reg_json, "Registered user JSON missing 'id'"
    assert "email" in reg_json, "Registered user JSON missing 'email'"
    user_id = reg_json["id"]
    assert isinstance(user_id, str) and _is_valid_uuid(user_id), "User id is not a valid UUID"
    assert reg_json["email"] == email, "Registered email does not match input"

    # ------------------------------------------------------------------
    # 3. Authenticate to obtain an access token
    # ------------------------------------------------------------------
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "username": email,
        "password": password,
        "grant_type": "password",  # optional but explicit
    }
    token_resp = requests.post(token_url, data=token_payload, timeout=10)
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_json = token_resp.json()
    assert isinstance(token_json, dict), "Token response is not a JSON object"
    assert "access_token" in token_json, "Token JSON missing 'access_token'"
    access_token = token_json["access_token"]
    assert isinstance(access_token, str) and len(access_token) > 0, "Access token is empty"

    # ------------------------------------------------------------------
    # 4. Retrieve the created user by ID using the token
    # ------------------------------------------------------------------
    get_user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    get_resp = requests.get(get_user_url, headers=headers, timeout=10)
    assert 200 <= get_resp.status_code < 300, f"Get user failed: {get_resp.text}"
    get_json = get_resp.json()
    assert isinstance(get_json, dict), "Get user response is not a JSON object"
    # Verify required fields
    assert "id" in get_json, "User JSON missing 'id'"
    assert "email" in get_json, "User JSON missing 'email'"
    # Verify values match registration
    assert get_json["id"] == user_id, "Returned user id does not match registered id"
    assert get_json["email"] == email, "Returned email does not match registered email"
    # Verify types
    assert isinstance(get_json["id"], str) and _is_valid_uuid(get_json["id"]), "Returned id is not a valid UUID"
    assert isinstance(get_json["email"], str) and re.fullmatch(r"[^@]+@[^@]+\.[^@]+", get_json["email"]), "Returned email is not a valid email"
