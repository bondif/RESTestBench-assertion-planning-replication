import pytest
import requests

BASE_URL = "http://localhost:8000"
SIGNUP_ENDPOINT = f"{BASE_URL}/api/v1/users/signup"


def test_register_user_null_email_rejected():
    """
    Verify that registering a user with a null email is rejected with a 422 validation error.
    """
    payload = {
        "email": None,                     # Null email should trigger validation error
        "password": "StrongPass123!",      # Valid password meeting length requirements
        # "full_name" is optional and omitted
    }

    response = requests.post(SIGNUP_ENDPOINT, json=payload)

    # Expect HTTP 422 Unprocessable Entity
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"

    # Response must be JSON and follow HTTPValidationError schema
    try:
        data = response.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")

    # Must contain a 'detail' field that is a list
    assert isinstance(data, dict), "Response JSON is not an object"
    assert "detail" in data, "Response JSON missing 'detail' field"
    detail = data["detail"]
    assert isinstance(detail, list), "'detail' field is not a list"
    assert len(detail) > 0, "'detail' list is empty"

    # At least one validation error should refer to the 'email' field
    email_error_found = False
    for err in detail:
        # Each error should be a dict with required keys
        assert isinstance(err, dict), "Each error entry must be an object"
        for key in ("loc", "msg", "type"):
            assert key in err, f"Error entry missing required key '{key}'"

        # Check that the location points to the email field
        loc = err["loc"]
        assert isinstance(loc, list), "'loc' must be a list"
        if "email" in loc:
            email_error_found = True
            # Optional: verify the message indicates a null value is not allowed
            assert "none is not an allowed value" in err["msg"].lower() or "field required" in err["msg"].lower(), (
                f"Unexpected validation message for email: {err['msg']}"
            )

    assert email_error_found, "No validation error for the 'email' field was reported"
