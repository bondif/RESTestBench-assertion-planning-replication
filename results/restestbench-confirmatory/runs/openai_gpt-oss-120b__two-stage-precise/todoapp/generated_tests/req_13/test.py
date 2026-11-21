import json

import pytest
import requests

BASE_URL = "http://localhost:5000"


@pytest.fixture(scope="module")
def user_credentials():
    """Credentials used for registration and login."""
    return {
        "email": "testuser@example.com",
        "password": "SecureP@ss123",
    }


def test_register_and_login(user_credentials):
    # ---- Register ---------------------------------------------------------
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        headers={"Content-Type": "application/json"},
        data=json.dumps(user_credentials),
    )
    # Assertion 1: registration returns HTTP 200
    assert register_resp.status_code == 200, f"Unexpected status {register_resp.status_code}"

    # ---- Login ------------------------------------------------------------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        headers={"Content-Type": "application/json"},
        data=json.dumps(user_credentials),
    )
    # Assertion 2a: login returns HTTP 200
    assert login_resp.status_code == 200, f"Unexpected status {login_resp.status_code}"

    # Assertion 2b: response body contains a non‑empty 'accessToken' field
    login_json = login_resp.json()
    assert "accessToken" in login_json, "'accessToken' field missing in login response"
    assert isinstance(login_json["accessToken"], str) and login_json["accessToken"], \
        "'accessToken' field is empty or not a string"
