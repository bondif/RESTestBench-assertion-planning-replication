import pytest
import requests

BASE_URL = "http://localhost:8000"
SIGNUP_ENDPOINT = f"{BASE_URL}/api/v1/users/signup"


def test_signup_full_name_exceeds_max_length():
    """
    Attempt to register a user with a full_name that is 256 characters long.
    The API should reject the request with a 422 Validation Error because the
    maximum allowed length for full_name is 255 characters.
    """
    payload = {
        "email": "test49@example.com",
        "password": "validpass123",
        "full_name": "a" * 256,  # 256 characters, exceeds the 255 limit
    }

    response = requests.post(SIGNUP_ENDPOINT, json=payload)

    # Verify HTTP status code
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"

    # Verify response is JSON and follows HTTPValidationError schema
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    # Must contain a 'detail' field that is a list
    assert "detail" in data, "Response JSON missing 'detail' field"
    assert isinstance(data["detail"], list), "'detail' field is not a list"

    # Each item in 'detail' should have 'loc', 'msg', and 'type'
    for error in data["detail"]:
        assert isinstance(error, dict), "Each error entry must be a dict"
        for key in ("loc", "msg", "type"):
            assert key in error, f"Error entry missing required key '{key}'"
        assert isinstance(error["loc"], list), "'loc' must be a list"
        assert isinstance(error["msg"], str), "'msg' must be a string"
        assert isinstance(error["type"], str), "'type' must be a string"

    # At least one validation error should point to the 'full_name' field
    full_name_errors = [
        err for err in data["detail"]
        if any(part == "full_name" for part in err["loc"])
    ]
    assert full_name_errors, "No validation error reported for 'full_name' field"
