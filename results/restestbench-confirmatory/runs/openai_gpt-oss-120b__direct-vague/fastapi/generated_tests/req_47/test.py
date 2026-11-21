import pytest
import requests

BASE_URL = "http://localhost:8000"
REGISTER_ENDPOINT = f"{BASE_URL}/api/v1/users/signup"


def test_register_user_password_too_short():
    """
    Verify that the registration endpoint rejects a password that is only 7 characters long.
    Expected outcome: HTTP 422 with a validation error indicating the minimum length requirement.
    """
    payload = {
        "email": "shortpwd_user@example.com",
        "password": "1234567",  # 7 characters, below the required minimum of 8
        "full_name": "Test User"
    }

    response = requests.post(REGISTER_ENDPOINT, json=payload)

    # Assert that the response status code indicates a validation error
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"

    json_body = response.json()

    # The response must contain a 'detail' field that is a list
    assert "detail" in json_body, "Response JSON does not contain 'detail' field"
    assert isinstance(json_body["detail"], list), "'detail' field is not a list"

    # Find the validation error related to the password field
    password_errors = [
        err for err in json_body["detail"]
        if err.get("loc") == ["body", "password"]
    ]
    assert password_errors, "No validation error for the password field found"

    # There should be exactly one password-related error
    password_error = password_errors[0]

    # Verify the error message mentions the minimum length requirement
    expected_msg_fragment = "ensure this value has at least 8 characters"
    actual_msg = password_error.get("msg", "")
    assert expected_msg_fragment in actual_msg.lower(), (
        f"Expected error message to contain '{expected_msg_fragment}', got '{actual_msg}'"
    )

    # Verify the error type corresponds to a min length violation
    expected_type = "value_error.any_str.min_length"
    actual_type = password_error.get("type", "")
    assert actual_type == expected_type, (
        f"Expected error type '{expected_type}', got '{actual_type}'"
    )
