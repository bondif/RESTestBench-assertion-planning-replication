import pytest
import requests

BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
GET_USER_URL_TEMPLATE = f"{BASE_URL}/api/v1/users/{{user_id}}"

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"


def _login_as_admin() -> str:
    """Return a Bearer token for the admin user."""
    resp = requests.post(
        LOGIN_URL,
        data={"username": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert "access_token" in data, "access_token missing in login response"
    return data["access_token"]


def test_get_user_by_invalid_uuid():
    token = _login_as_admin()
    headers = {"Authorization": f"Bearer {token}"}

    # Use an obviously invalid UUID string
    invalid_uuid = "not-a-uuid"
    url = GET_USER_URL_TEMPLATE.format(user_id=invalid_uuid)

    resp = requests.get(url, headers=headers)

    # The endpoint should reject the malformed UUID with a 422 status
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"

    json_body = resp.json()
    # Verify the structure of the validation error response
    assert isinstance(json_body, dict), "Response is not a JSON object"
    assert "detail" in json_body, "'detail' field missing in validation error response"
    detail = json_body["detail"]
    assert isinstance(detail, list) and len(detail) > 0, "'detail' should be a non‑empty list"

    # Find the error entry that refers to the path parameter `user_id`
    path_error = None
    for err in detail:
        if (
            isinstance(err, dict)
            and err.get("loc") == ["path", "user_id"]
        ):
            path_error = err
            break

    assert path_error is not None, "No validation error for path parameter 'user_id' found"
    # Ensure the error contains a message and a type
    assert "msg" in path_error and isinstance(path_error["msg"], str) and path_error["msg"]
    assert "type" in path_error and isinstance(path_error["type"], str) and path_error["type"]
