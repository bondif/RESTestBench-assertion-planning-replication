import pytest
import requests

BASE_URL = "http://localhost:8000"
LOGIN_ENDPOINT = f"{BASE_URL}/api/v1/login/access-token"
ME_ENDPOINT = f"{BASE_URL}/api/v1/users/me"

SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"


def test_superuser_auth_and_me_endpoint():
    # 1. Authenticate and obtain token
    login_response = requests.post(
        LOGIN_ENDPOINT,
        data={
            "username": SUPERUSER_EMAIL,
            "password": SUPERUSER_PASSWORD,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=10,
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"

    login_json = login_response.json()
    # Verify token structure
    assert isinstance(login_json, dict), "Login response is not a JSON object"
    assert "access_token" in login_json, "Missing 'access_token' in login response"
    assert "token_type" in login_json, "Missing 'token_type' in login response"

    access_token = login_json["access_token"]
    token_type = login_json["token_type"]

    assert isinstance(access_token, str) and access_token, "'access_token' is empty or not a string"
    assert isinstance(token_type, str), "'token_type' is not a string"
    assert token_type.lower() == "bearer", f"Expected token_type 'bearer', got '{token_type}'"

    # 2. Call protected endpoint with the token
    headers = {"Authorization": f"Bearer {access_token}"}
    me_response = requests.get(ME_ENDPOINT, headers=headers, timeout=10)
    assert me_response.status_code == 200, f"/users/me request failed: {me_response.text}"

    me_json = me_response.json()
    assert isinstance(me_json, dict), "/users/me response is not a JSON object"
    assert "email" in me_json, "Missing 'email' in /users/me response"
    assert me_json["email"] == SUPERUSER_EMAIL, (
        f"Expected email '{SUPERUSER_EMAIL}', got '{me_json.get('email')}'"
    )
