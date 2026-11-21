import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> dict:
    """Helper to register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
        timeout=5,
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"
    data = resp.json()
    # Verify expected fields
    assert isinstance(data, dict)
    assert "email" in data and data["email"] == email
    assert "id" in data and isinstance(data["id"], str)
    return data


def test_reset_password_invalid_token():
    """
    Reset a password with an invalid reset token and confirm the reset is rejected.
    """
    # ----------------------------------------------------------------------
    # Arrange – create a fresh user (so the test can run repeatedly)
    # ----------------------------------------------------------------------
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    password = "StrongPass1!"
    full_name = "Test User"
    _register_user(email=unique_email, password=password, full_name=full_name)

    # ----------------------------------------------------------------------
    # Act – attempt to reset the password using a deliberately invalid token
    # ----------------------------------------------------------------------
    invalid_token = "this-token-is-not-valid-12345"
    new_password = "NewStrongPass2!"
    reset_payload = {"token": invalid_token, "new_password": new_password}

    resp = requests.post(
        f"{BASE_URL}/api/v1/reset-password/",
        json=reset_payload,
        timeout=5,
    )

    # ----------------------------------------------------------------------
    # Assert – the API must reject the request with a validation error
    # ----------------------------------------------------------------------
    # The specification defines a 422 response for validation errors.
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"

    json_body = resp.json()
    # The error body must follow the HTTPValidationError schema.
    assert isinstance(json_body, dict), "Response body is not a JSON object"
    assert "detail" in json_body, "Missing 'detail' key in error response"
    detail = json_body["detail"]
    assert isinstance(detail, list) and len(detail) > 0, "'detail' should be a non‑empty list"

    # Each item should conform to ValidationError schema.
    for err in detail:
        assert isinstance(err, dict), "Each error entry must be a dict"
        for key in ("loc", "msg", "type"):
            assert key in err, f"Error entry missing required key '{key}'"

    # At least one error should point to the 'token' field.
    token_error_present = any(
        err["loc"][-1] == "token" for err in detail if isinstance(err.get("loc"), list)
    )
    assert token_error_present, "No validation error reported for the 'token' field"
