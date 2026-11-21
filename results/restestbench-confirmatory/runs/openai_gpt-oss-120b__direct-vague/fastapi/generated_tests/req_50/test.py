import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str = "Test User"):
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"
    data = resp.json()
    assert "email" in data and data["email"] == email
    assert "id" in data
    return data["id"]


def _login(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": email,
            "password": password,
            "scope": "",
        },
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data
    return token_data["access_token"]


def test_update_password_rejects_too_short_new_password():
    # Arrange: create a unique test user
    test_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    original_password = "StrongPass123"
    _register_user(email=test_email, password=original_password)

    # Act: obtain auth token
    token = _login(email=test_email, password=original_password)

    # Attempt to update password with a 7‑character new password
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "current_password": original_password,
        "new_password": "short7",  # exactly 7 characters
    }
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password", json=payload, headers=headers
    )

    # Assert: API must reject with 422 Validation Error
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"
    json_body = resp.json()
    assert "detail" in json_body, "Response missing 'detail' field"
    assert isinstance(json_body["detail"], list), "'detail' should be a list"

    # Find an error entry that refers to the new_password field
    new_password_errors = [
        err for err in json_body["detail"] if "new_password" in err.get("loc", [])
    ]
    assert new_password_errors, "No validation error reported for 'new_password'"

    # Verify the error message mentions minimum length (optional strictness)
    expected_msg_fragment = "at least 8 characters"
    assert any(
        expected_msg_fragment.lower() in err.get("msg", "").lower()
        for err in new_password_errors
    ), f"Error message does not mention minimum length: {new_password_errors}"
