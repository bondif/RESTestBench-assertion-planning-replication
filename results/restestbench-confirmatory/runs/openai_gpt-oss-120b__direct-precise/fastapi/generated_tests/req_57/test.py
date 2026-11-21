import pytest
import requests

BASE_URL = "http://localhost:8000"
SIGNUP_ENDPOINT = f"{BASE_URL}/api/v1/users/signup"


def test_signup_invalid_email_returns_422():
    # Arrange: payload with an invalid email format
    payload = {
        "email": "not-an-email",          # invalid format, should trigger validation error
        "password": "validpass123",       # meets password constraints (8-40 chars)
        "full_name": "Test User"
    }

    # Act: send POST request to the signup endpoint
    response = requests.post(SIGNUP_ENDPOINT, json=payload)

    # Assert: HTTP status code must be 422 Unprocessable Entity
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"

    # Assert: response must be JSON and contain the expected validation error structure
    try:
        data = response.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")

    # The schema defines a top‑level "detail" field containing a list of errors
    assert isinstance(data, dict), "Response JSON should be an object"
    assert "detail" in data, "Response JSON must contain a 'detail' key"
    assert isinstance(data["detail"], list), "'detail' must be a list"

    # At least one error should refer to the email field
    email_error_found = False
    for error in data["detail"]:
        # Each error must be a dict with loc, msg, and type
        assert isinstance(error, dict), "Each error entry must be an object"
        for key in ("loc", "msg", "type"):
            assert key in error, f"Error entry missing required key '{key}'"
        # loc is a list indicating where the error occurred
        assert isinstance(error["loc"], list), "'loc' must be a list"
        # Check if the error location points to the email field
        if "email" in error["loc"]:
            email_error_found = True
            # Optionally, verify that the message mentions an email format issue
            assert "email" in error["msg"].lower() or "valid email" in error["msg"].lower(), (
                f"Unexpected email error message: {error['msg']}"
            )
    assert email_error_found, "Expected a validation error for the 'email' field"
