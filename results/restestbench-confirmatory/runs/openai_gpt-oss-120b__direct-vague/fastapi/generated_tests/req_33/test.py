import pytest
import requests

BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
UPDATE_PASSWORD_URL = f"{BASE_URL}/api/v1/users/me/password"

SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"


def get_access_token(email: str, password: str) -> str:
    """Obtain a JWT access token using the password grant."""
    payload = {
        "username": email,
        "password": password,
        # grant_type defaults to "password" in the spec; omit to let server handle it
    }
    resp = requests.post(LOGIN_URL, data=payload)
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert "access_token" in data, "Token response missing 'access_token'"
    return data["access_token"]


def test_superuser_cannot_change_password_to_current():
    # 1. Authenticate as the superuser
    token = get_access_token(SUPERUSER_EMAIL, SUPERUSER_PASSWORD)
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Attempt to change password to the same current password
    payload = {
        "current_password": SUPERUSER_PASSWORD,
        "new_password": SUPERUSER_PASSWORD,
    }
    resp = requests.patch(UPDATE_PASSWORD_URL, json=payload, headers=headers)

    # 3. Verify the operation is rejected
    assert resp.status_code == 422, (
        f"Expected status 422 when setting the same password, got {resp.status_code}. "
        f"Response body: {resp.text}"
    )
    json_body = resp.json()
    # The API should return a validation error structure
    assert isinstance(json_body, dict), "Response is not a JSON object"
    assert "detail" in json_body, "Response missing 'detail' field for validation errors"
    assert isinstance(json_body["detail"], list), "'detail' field should be a list"

    # Optional: ensure at least one error mentions the password being unchanged
    error_messages = [err.get("msg", "").lower() for err in json_body["detail"] if isinstance(err, dict)]
    assert any(
        "new password" in msg and ("same" in msg or "different" in msg) for msg in error_messages
    ), "Validation error does not indicate that the new password must differ from the current one"
