import pytest
import requests

BASE_URL = "http://localhost:8000"


def _login_as_admin() -> str:
    """Obtain a JWT access token for the default admin user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": "admin@example.com", "password": "password123"},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    payload = resp.json()
    assert isinstance(payload, dict), "Login response is not a JSON object"
    assert "access_token" in payload, "Missing access_token in login response"
    return payload["access_token"]


def test_admin_duplicate_user_creation_is_rejected():
    """
    Verify that creating a user with the same email as an existing admin
    (admin@example.com) is rejected.
    """
    token = _login_as_admin()
    headers = {"Authorization": f"Bearer {token}"}

    # Attempt to create a duplicate admin user
    duplicate_user = {
        "email": "admin@example.com",
        "password": "password123",
        "full_name": "Admin Duplicate",
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=duplicate_user,
        headers=headers,
    )

    # The request must not succeed
    assert resp.status_code in (400, 422), f"Unexpected status code: {resp.status_code}"
    body = resp.json()
    assert isinstance(body, dict), "Error response is not a JSON object"

    if resp.status_code == 422:
        # FastAPI validation error shape
        assert "detail" in body, "Missing 'detail' in 422 response"
        assert isinstance(body["detail"], list), "'detail' should be a list"
        # At least one validation error should mention the email field
        assert any(
            "email" in (err.get("msg", "").lower() + " " + " ".join(map(str, err.get("loc", []))).lower())
            for err in body["detail"]
        ), "No validation error mentions the email field"
    else:
        # Generic 400 error shape
        assert "detail" in body, "Missing 'detail' in 400 response"
        assert isinstance(body["detail"], str), "'detail' should be a string"
        # The message should indicate a duplicate email problem
        lowered = body["detail"].lower()
        assert ("email" in lowered and ("already" in lowered or "exists" in lowered)) or "duplicate" in lowered, (
            "Error message does not indicate duplicate email"
        )
