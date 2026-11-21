import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_cannot_delete_self():
    # 1. Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not JSON object"
    assert "access_token" in login_json, "access_token missing in login response"
    access_token = login_json["access_token"]
    assert isinstance(access_token, str) and access_token, "access_token is not a non‑empty string"

    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Retrieve current user details to get user id
    me_url = f"{BASE_URL}/api/v1/users/me"
    me_resp = requests.get(me_url, headers=auth_headers)
    assert me_resp.status_code == 200, f"Fetching current user failed: {me_resp.text}"
    me_json = me_resp.json()
    assert isinstance(me_json, dict), "User me response is not JSON object"
    assert "id" in me_json, "User id missing in me response"
    user_id = me_json["id"]
    assert isinstance(user_id, str) and user_id, "User id is not a non‑empty string"

    # 3. Attempt to delete the superuser by id
    delete_url = f"{BASE_URL}/api/v1/users/{user_id}"
    delete_resp = requests.delete(delete_url, headers=auth_headers)
    assert delete_resp.status_code == 403, (
        f"Expected 403 when deleting superuser, got {delete_resp.status_code}: {delete_resp.text}"
    )
    delete_json = delete_resp.json()
    assert isinstance(delete_json, dict), "Delete response is not JSON object"
    assert "detail" in delete_json, "Delete response missing 'detail' field"
    expected_detail = "Super users are not allowed to delete themselves"
    assert delete_json["detail"] == expected_detail, (
        f"Unexpected detail message: expected '{expected_detail}', got '{delete_json['detail']}'"
    )
