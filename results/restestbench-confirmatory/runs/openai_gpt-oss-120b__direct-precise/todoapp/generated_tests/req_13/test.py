import requests
import pytest

BASE_URL = "http://localhost:5000"
REGISTER_ENDPOINT = f"{BASE_URL}/users/register"
LOGIN_ENDPOINT = f"{BASE_URL}/users/login"

TEST_EMAIL = "testuser@example.com"
TEST_PASSWORD = "SecureP@ss123"


def test_user_register_and_login():
    # ---- Register -----------------------------------------------------------
    register_payload = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    }
    register_resp = requests.post(REGISTER_ENDPOINT, json=register_payload)

    # Verify registration succeeded
    assert register_resp.status_code == 200, (
        f"Expected 200 OK from register, got {register_resp.status_code}. "
        f"Response body: {register_resp.text}"
    )

    # ---- Login --------------------------------------------------------------
    login_payload = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    }
    login_resp = requests.post(LOGIN_ENDPOINT, json=login_payload)

    # Verify login succeeded
    assert login_resp.status_code == 200, (
        f"Expected 200 OK from login, got {login_resp.status_code}. "
        f"Response body: {login_resp.text}"
    )

    # Verify response structure and content
    try:
        data = login_resp.json()
    except ValueError as e:
        pytest.fail(f"Login response is not valid JSON: {e}")

    # Expected keys according to the OpenAPI spec
    expected_keys = {"tokenType", "accessToken", "expiresIn", "refreshToken"}
    missing_keys = expected_keys - data.keys()
    assert not missing_keys, f"Missing keys in login response: {missing_keys}"

    # tokenType should be a non‑empty string, typically "Bearer"
    assert isinstance(data["tokenType"], str) and data["tokenType"], (
        "tokenType must be a non‑empty string"
    )
    # accessToken must be a non‑empty string
    assert isinstance(data["accessToken"], str) and data["accessToken"], (
        "accessToken must be a non‑empty string"
    )
    # expiresIn must be an integer (seconds)
    assert isinstance(data["expiresIn"], int), (
        f"expiresIn should be int, got {type(data['expiresIn']).__name__}"
    )
    # refreshToken must be a non‑empty string
    assert isinstance(data["refreshToken"], str) and data["refreshToken"], (
        "refreshToken must be a non‑empty string"
    )
