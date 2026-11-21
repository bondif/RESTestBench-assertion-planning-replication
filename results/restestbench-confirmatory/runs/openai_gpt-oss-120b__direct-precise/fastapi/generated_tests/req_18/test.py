import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_reset_password_invalid_token():
    # Step 1: Authenticate as superuser and obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_data)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not a JSON object"
    assert "access_token" in login_json, "Login response missing 'access_token'"
    access_token = login_json["access_token"]
    assert isinstance(access_token, str) and access_token, "Invalid access token received"

    # Step 2: Attempt to reset password with an invalid token
    reset_url = f"{BASE_URL}/api/v1/reset-password/"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    reset_payload = {
        "new_password": "changethis",
        "token": "invalid",
    }
    reset_resp = requests.post(reset_url, json=reset_payload, headers=headers)

    # Step 3: Verify the response
    assert reset_resp.status_code == 400, (
        f"Expected status 400, got {reset_resp.status_code}: {reset_resp.text}"
    )
    try:
        resp_json = reset_resp.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")
    assert isinstance(resp_json, dict), "Response JSON is not an object"
    assert "detail" in resp_json, "Response JSON missing 'detail' field"
    assert resp_json["detail"] == "Invalid token", (
        f"Expected detail 'Invalid token', got {resp_json['detail']!r}"
    )
