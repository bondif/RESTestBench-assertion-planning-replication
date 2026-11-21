import pytest
import requests

BASE_URL = "http://localhost:8000"
SIGNUP_ENDPOINT = f"{BASE_URL}/api/v1/users/signup"


def test_signup_password_too_long():
    # Arrange: create payload with a password longer than the allowed 40 characters
    payload = {
        "email": "test48@example.com",
        "password": "a" * 129,  # exactly 129 characters
        "full_name": "Test User",
    }

    # Act: send POST request to the signup endpoint
    response = requests.post(SIGNUP_ENDPOINT, json=payload)

    # Assert: HTTP status code must be 422 (Unprocessable Entity)
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"

    # Assert: response must be JSON and contain a 'detail' field
    try:
        data = response.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")

    assert isinstance(data, dict), "Response JSON root should be an object"
    assert "detail" in data, "Response JSON must contain 'detail' key"
    assert isinstance(data["detail"], list), "'detail' must be a list"

    # Find a validation error entry that refers to the password field
    password_errors = [
        err for err in data["detail"]
        if isinstance(err, dict)
        and err.get("loc") == ["body", "password"]
    ]

    assert password_errors, "No validation error for the password field found"

    # Verify that the error message mentions the maximum length constraint (40)
    expected_msg_fragment = "at most 40 characters"
    assert any(
        expected_msg_fragment in err.get("msg", "").lower()
        for err in password_errors
    ), f"Password error message should mention max length {expected_msg_fragment}"
