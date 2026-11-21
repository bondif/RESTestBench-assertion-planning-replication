import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_update_nonexistent_user_returns_404():
    # 1. Authenticate as superuser and obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_data)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not a JSON object"
    assert "access_token" in login_json, "Login response missing access_token"
    access_token = login_json["access_token"]
    assert isinstance(access_token, str) and access_token, "access_token is not a non‑empty string"

    # 2. Generate a UUID that does not correspond to any existing user
    non_existent_user_id = str(uuid.uuid4())

    # 3. Attempt to update the non‑existent user
    update_url = f"{BASE_URL}/api/v1/users/{non_existent_user_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    payload = {"full_name": "Updated_full_name"}
    update_resp = requests.patch(update_url, json=payload, headers=headers)

    # 4. Verify the response
    assert update_resp.status_code == 404, (
        f"Expected status 404 for non‑existent user, got {update_resp.status_code}: {update_resp.text}"
    )
    resp_json = update_resp.json()
    assert isinstance(resp_json, dict), "Response body is not a JSON object"
    assert "detail" in resp_json, "Response JSON missing 'detail' field"
    expected_detail = "The user with this id does not exist in the system"
    assert resp_json["detail"] == expected_detail, (
        f"Unexpected detail message: expected '{expected_detail}', got '{resp_json['detail']}'"
    )
