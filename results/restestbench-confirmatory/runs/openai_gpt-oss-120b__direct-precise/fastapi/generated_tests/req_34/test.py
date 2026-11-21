import uuid
import random
import string

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _random_string(length: int) -> str:
    return "".join(random.choices(string.ascii_letters + string.digits, k=length))


def _generate_email() -> str:
    return f"test_{uuid.uuid4().hex}@example.com"


def _generate_password() -> str:
    # password length between 8 and 40 characters
    length = random.randint(8, 40)
    return _random_string(length)


def _generate_full_name() -> str:
    first = _random_string(random.randint(3, 8)).capitalize()
    last = _random_string(random.randint(3, 12)).capitalize()
    return f"{first} {last}"


def test_user_registration_and_login():
    # ----- Arrange -----
    email = _generate_email()
    password = _generate_password()
    full_name = _generate_full_name()

    register_payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }

    # ----- Act: Register -----
    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup", json=register_payload, timeout=10
    )

    # ----- Assert: Register -----
    assert register_resp.status_code == 200, f"Unexpected status {register_resp.status_code}"
    reg_json = register_resp.json()
    assert isinstance(reg_json, dict), "Register response is not a JSON object"
    # required fields
    assert reg_json.get("email") == email, "Returned email does not match"
    assert reg_json.get("full_name") == full_name, "Returned full_name does not match"
    assert "id" in reg_json, "User id missing in registration response"
    assert isinstance(reg_json["id"], str), "User id is not a string"

    # ----- Act: Login -----
    login_data = {
        "username": email,
        "password": password,
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=10,
    )

    # ----- Assert: Login -----
    assert login_resp.status_code == 200, f"Unexpected login status {login_resp.status_code}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not a JSON object"
    assert "access_token" in login_json, "access_token missing in login response"
    assert isinstance(login_json["access_token"], str), "access_token is not a string"
    # token_type may be omitted, but if present it should be 'bearer'
    if "token_type" in login_json:
        assert login_json["token_type"] == "bearer", "token_type is not 'bearer'"
