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
    login_response = requests.post(login_url, data=login_payload)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    login_json = login_response.json()
    assert "access_token" in login_json, "access_token missing in login response"
    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Attempt to delete the authenticated superuser's own account
    delete_url = f"{BASE_URL}/api/v1/users/me"
    delete_response = requests.delete(delete_url, headers=auth_headers)

    # 3. Verify the response
    assert delete_response.status_code == 403, (
        f"Expected status 403, got {delete_response.status_code}: {delete_response.text}"
    )
    delete_json = delete_response.json()
    assert isinstance(delete_json, dict), "Response is not a JSON object"
    assert "detail" in delete_json, "Response JSON does not contain 'detail' field"
    expected_detail = "Super users are not allowed to delete themselves"
    assert delete_json["detail"] == expected_detail, (
        f"Expected detail '{expected_detail}', got '{delete_json['detail']}'"
    )
