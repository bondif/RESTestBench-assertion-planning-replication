import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_password_too_short():
    """
    Attempt to register a user with a password that is shorter than the
    required minimum length (8). The API should respond with HTTP 422 and
    include a validation error for the password field.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test47@example.com",
        "password": "1234567",  # exactly 7 characters, below the 8‑char minimum
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload)

    # ---- Status code -------------------------------------------------------
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"

    # ---- Response body structure -------------------------------------------
    try:
        data = response.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")

    assert isinstance(data, dict), "Response JSON should be an object"
    assert "detail" in data, "Response JSON must contain a 'detail' key"
    assert isinstance(data["detail"], list), "'detail' must be a list"

    # ---- Validation error content -------------------------------------------
    password_error_found = False
    for err in data["detail"]:
        # each error should be a dict with loc, msg, type
        assert isinstance(err, dict), "Each error entry must be an object"
        for key in ("loc", "msg", "type"):
            assert key in err, f"Error entry missing required key '{key}'"

        # Check that the location points to the password field
        if err["loc"] == ["body", "password"]:
            password_error_found = True
            # The message should mention the minimum length requirement
            assert "at least 8 characters" in err["msg"].lower() or "ensure this value has at least 8 characters" in err["msg"].lower(), (
                f"Unexpected password error message: {err['msg']}"
            )

    assert password_error_found, "Expected a validation error for the password field"
