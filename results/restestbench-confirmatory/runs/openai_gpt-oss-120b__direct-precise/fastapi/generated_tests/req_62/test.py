import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_missing_password_validation_error():
    """
    Attempt to register a new user with a null password and verify that the API
    returns a 422 validation error indicating the missing/invalid password.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test62@example.com",
        "password": None,          # intentionally invalid
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload)

    # ---- Status code ----
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # ---- Content‑type ----
    assert response.headers.get("Content-Type", "").startswith(
        "application/json"
    ), "Response is not JSON"

    # ---- JSON structure ----
    data = response.json()
    assert isinstance(data, dict), "Response JSON is not an object"
    assert "detail" in data, "Missing 'detail' field in validation error response"
    detail = data["detail"]
    assert isinstance(detail, list), "'detail' should be a list"

    # ---- At least one error should refer to the password field ----
    password_error_found = False
    for err in detail:
        # each error must be a dict with required keys
        assert isinstance(err, dict), "Each error entry must be an object"
        for key in ("loc", "msg", "type"):
            assert key in err, f"Error entry missing required key '{key}'"

        # loc is a list like ["body", "password"]
        loc = err["loc"]
        assert isinstance(loc, list), "'loc' should be a list"
        if "password" in loc:
            password_error_found = True
            # optional: check that the message mentions password
            assert "password" in err["msg"].lower(), "Error message does not mention password"

    assert password_error_found, "No validation error for the 'password' field was reported"
