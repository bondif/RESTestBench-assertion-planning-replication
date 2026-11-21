import uuid
import requests
import pytest


BASE_URL = "http://localhost:8000"
REGISTER_ENDPOINT = f"{BASE_URL}/api/v1/users/signup"


def test_register_user_null_password():
    """
    Verify that user registration rejects a null password.
    The API should respond with HTTP 422 and a validation error
    indicating that the password field does not accept null.
    """
    # Generate a unique email to avoid conflicts on repeated runs
    unique_email = f"{uuid.uuid4()}@example.com"

    payload = {
        "email": unique_email,
        "password": None,          # Intentionally null
        "full_name": "Test User"
    }

    response = requests.post(REGISTER_ENDPOINT, json=payload)

    # Expect validation failure
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    json_body = response.json()
    # The response must contain a 'detail' key with a list of errors
    assert isinstance(json_body, dict), "Response body is not a JSON object"
    assert "detail" in json_body, "'detail' field missing in response"
    assert isinstance(json_body["detail"], list), "'detail' is not a list"

    # Find an error entry that refers to the password field
    password_errors = [
        err for err in json_body["detail"]
        if isinstance(err, dict) and err.get("loc") and "password" in err["loc"]
    ]
    assert password_errors, "No validation error for 'password' field found"

    # Verify the error message indicates that null is not allowed
    for err in password_errors:
        msg = err.get("msg", "")
        err_type = err.get("type", "")
        assert (
            "none is not an allowed value" in msg.lower()
            or "field required" in msg.lower()
        ), f"Unexpected error message for password: {msg}"
        # FastAPI typically uses this error type for null values
        assert err_type in ("type_error.none.not_allowed", "value_error.missing"), (
            f"Unexpected error type for password: {err_type}"
        )
