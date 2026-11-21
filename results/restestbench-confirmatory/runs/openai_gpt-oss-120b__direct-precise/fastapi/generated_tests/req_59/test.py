import pytest
import requests


def test_get_user_invalid_uuid():
    base_url = "http://localhost:8000"

    # 1. Obtain an access token as the superuser
    login_url = f"{base_url}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code} {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not JSON"
    access_token = login_json.get("access_token")
    assert isinstance(access_token, str) and access_token, "Missing or empty access_token"

    # 2. Attempt to GET a user with an invalid UUID
    headers = {"Authorization": f"Bearer {access_token}"}
    invalid_user_url = f"{base_url}/api/v1/users/not-a-uuid"
    user_resp = requests.get(invalid_user_url, headers=headers)

    # 3. Verify the response is a validation error (422) with the expected structure
    assert user_resp.status_code == 422, f"Expected 422, got {user_resp.status_code}: {user_resp.text}"
    resp_json = user_resp.json()
    assert isinstance(resp_json, dict), "Response body is not a JSON object"
    assert "detail" in resp_json, "Missing 'detail' field in validation error response"

    detail = resp_json["detail"]
    assert isinstance(detail, list) and detail, "'detail' should be a non‑empty list"

    for err in detail:
        assert isinstance(err, dict), "Each error entry must be a dict"
        assert {"loc", "msg", "type"} <= err.keys(), "Error entry missing required keys"
        assert isinstance(err["loc"], list), "'loc' must be a list"
        assert isinstance(err["msg"], str), "'msg' must be a string"
        assert isinstance(err["type"], str), "'type' must be a string"

    # At least one error should point to the path parameter 'user_id'
    assert any(err["loc"] == ["path", "user_id"] for err in detail), (
        "Expected a validation error for the path parameter 'user_id'"
    )
