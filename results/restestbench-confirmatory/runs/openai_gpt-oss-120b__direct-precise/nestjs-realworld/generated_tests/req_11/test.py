import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_login_password_verification():
    # ------------------------------------------------------------------
    # 1. Register a new user
    # ------------------------------------------------------------------
    register_payload = {
        "user": {
            "username": "logintest1",
            "email": "logintest1@test.com",
            "password": "correctpass123",
        }
    }
    reg_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert reg_resp.status_code == 201, f"Registration failed: {reg_resp.status_code} {reg_resp.text}"
    reg_json = reg_resp.json()
    assert isinstance(reg_json, dict), "Registration response is not JSON object"
    assert "user" in reg_json, "Registration response missing 'user' key"
    reg_user = reg_json["user"]
    assert isinstance(reg_user, dict), "'user' field is not an object"
    # optional sanity checks
    assert reg_user.get("email") == "logintest1@test.com"
    assert reg_user.get("username") == "logintest1"

    # ------------------------------------------------------------------
    # 2. Login with correct credentials
    # ------------------------------------------------------------------
    login_payload = {
        "user": {
            "email": "logintest1@test.com",
            "password": "correctpass123",
        }
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert login_resp.status_code == 201, f"Login (correct) failed: {login_resp.status_code} {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not JSON object"
    assert "user" in login_json, "Login response missing 'user' key"
    login_user = login_json["user"]
    assert isinstance(login_user, dict), "'user' field is not an object"
    assert login_user.get("email") == "logintest1@test.com", "Logged‑in email does not match"
    assert login_user.get("username") == "logintest1", "Logged‑in username does not match"
    token = login_user.get("token")
    assert isinstance(token, str) and token, "Token is missing or empty"

    # ------------------------------------------------------------------
    # 3. Login with wrong password – should be unauthorized
    # ------------------------------------------------------------------
    wrong_payload = {
        "user": {
            "email": "logintest1@test.com",
            "password": "wrongpass456",
        }
    }
    wrong_resp = requests.post(f"{BASE_URL}/users/login", json=wrong_payload)
    assert wrong_resp.status_code == 401, f"Login (wrong password) expected 401, got {wrong_resp.status_code} {wrong_resp.text}"
