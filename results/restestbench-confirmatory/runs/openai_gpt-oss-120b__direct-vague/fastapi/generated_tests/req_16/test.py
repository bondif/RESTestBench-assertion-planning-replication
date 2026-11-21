import pytest
import requests


def test_password_recovery_non_existing_user():
    """
    Verify that attempting to recover a password for an email that does not exist
    is rejected by the API.
    """
    base_url = "http://localhost:8000"
    # Use a clearly non‑existent email address
    email = "nonexistent_user_12345@example.com"
    url = f"{base_url}/api/v1/password-recovery/{email}"

    response = requests.post(url)

    # The API should reject the request – according to the spec this is a 422 validation error
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"

    # Response must be JSON with a 'detail' field describing the validation error(s)
    json_body = response.json()
    assert isinstance(json_body, dict), "Response body is not a JSON object"
    assert "detail" in json_body, "Missing 'detail' key in error response"
    assert isinstance(json_body["detail"], list), "'detail' should be a list"

    # Each error entry should contain the standard ValidationError fields
    for error in json_body["detail"]:
        assert isinstance(error, dict), "Each error entry must be a dict"
        for field in ("loc", "msg", "type"):
            assert field in error, f"Error entry missing required field '{field}'"
