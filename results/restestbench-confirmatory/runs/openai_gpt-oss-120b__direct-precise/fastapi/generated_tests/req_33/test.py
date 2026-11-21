import pytest
import requests

API_BASE_URL = "http://localhost:8000"


def test_update_password_same_as_current():
    # 1. Authenticate as superuser and obtain access token
    token_url = f"{API_BASE_URL}/api/v1/login/access-token"
    auth_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    token_resp = requests.post(token_url, data=auth_payload)
    assert token_resp.status_code == 200, f"Unexpected status {token_resp.status_code} from token endpoint"
    token_json = token_resp.json()
    assert isinstance(token_json, dict), "Token response is not a JSON object"
    assert "access_token" in token_json, "access_token missing in token response"
    access_token = token_json["access_token"]
    assert isinstance(access_token, str) and access_token, "access_token is not a non‑empty string"

    # 2. Attempt to update password with same current and new password
    pwd_url = f"{API_BASE_URL}/api/v1/users/me/password"
    headers = {"Authorization": f"Bearer {access_token}"}
    pwd_payload = {
        "current_password": "password123",
        "new_password": "password123",
    }
    pwd_resp = requests.patch(pwd_url, json=pwd_payload, headers=headers)

    # 3. Verify the response
    assert pwd_resp.status_code == 400, f"Expected 400, got {pwd_resp.status_code}"
    resp_json = pwd_resp.json()
    assert isinstance(resp_json, dict), "Password update response is not a JSON object"
    assert "detail" in resp_json, "'detail' field missing in error response"
    assert resp_json["detail"] == "New password cannot be the same as the current one", (
        f"Unexpected detail message: {resp_json['detail']}"
    )
