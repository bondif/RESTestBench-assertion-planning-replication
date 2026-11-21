import pytest
import requests


@pytest.mark.parametrize(
    "payload",
    [
        {
            "email": "not-an-email",
            "password": "ValidPass123!",
            "full_name": "Test User",
        }
    ],
)
def test_register_user_invalid_email(payload):
    """
    Ensure that the user registration endpoint rejects an invalid email format
    and returns a 422 validation error with appropriate details.
    """
    base_url = "http://localhost:8000"
    url = f"{base_url}/api/v1/users/signup"

    response = requests.post(url, json=payload)

    # The request must be rejected with a 422 Unprocessable Entity status
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # Response must be JSON and contain a 'detail' field with validation errors
    try:
        data = response.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")

    assert isinstance(data, dict), "Response JSON should be an object"
    assert "detail" in data, "Response JSON must contain 'detail' key"
    assert isinstance(data["detail"], list), "'detail' must be a list"

    # Find the validation error related to the email field
    email_error = next(
        (err for err in data["detail"] if isinstance(err, dict) and "email" in err.get("loc", [])),
        None,
    )
    assert email_error is not None, "No validation error for the email field found"

    # Verify the structure of the validation error
    assert "loc" in email_error and isinstance(email_error["loc"], list), "'loc' missing or not a list"
    assert "msg" in email_error and isinstance(email_error["msg"], str), "'msg' missing or not a string"
    assert "type" in email_error and isinstance(email_error["type"], str), "'type' missing or not a string"

    # The error type for an invalid email should be 'value_error.email'
    assert email_error["type"] == "value_error.email", f"Unexpected error type: {email_error['type']}"
    # The message should mention that the value is not a valid email address
    assert "email address" in email_error["msg"].lower(), f"Unexpected error message: {email_error['msg']}"
