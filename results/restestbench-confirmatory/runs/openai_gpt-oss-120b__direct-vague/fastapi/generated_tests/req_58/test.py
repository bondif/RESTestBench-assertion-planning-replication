import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str) -> None:
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": "Test User"},
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"


def _login(email: str, password: str) -> str:
    """Login and return the access token."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert "access_token" in data, "Missing access_token in login response"
    return data["access_token"]


def _patch_me(token: str, payload: dict) -> requests.Response:
    """Send a PATCH request to /api/v1/users/me with the given payload."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.patch(f"{BASE_URL}/api/v1/users/me", json=payload, headers=headers)


def test_update_user_invalid_email():
    # Arrange: create a unique test user
    test_email = f"{uuid.uuid4()}@example.com"
    test_password = "StrongPass123"
    _register_user(test_email, test_password)

    # Act: obtain auth token
    token = _login(test_email, test_password)

    # Act: attempt to update email with an invalid format
    invalid_email = "invalid@"
    resp = _patch_me(token, {"email": invalid_email})

    # Assert: API must reject the request with 422 Unprocessable Entity
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"

    # Assert: response body follows HTTPValidationError schema
    json_body = resp.json()
    assert isinstance(json_body, dict), "Response JSON is not an object"
    assert "detail" in json_body, "Missing 'detail' field in validation error response"
    detail = json_body["detail"]
    assert isinstance(detail, list) and len(detail) > 0, "'detail' should be a non‑empty list"

    # Find the validation error concerning the email field
    email_errors = [
        err for err in detail
        if isinstance(err, dict)
        and err.get("loc") == ["body", "email"]
    ]
    assert email_errors, "No validation error entry for the email field"

    # Verify the error message mentions an invalid email address
    error_msg = email_errors[0].get("msg", "")
    assert isinstance(error_msg, str), "Error message is not a string"
    assert "email" in error_msg.lower() or "valid email" in error_msg.lower(), (
        f"Unexpected error message for email validation: {error_msg}"
    )
