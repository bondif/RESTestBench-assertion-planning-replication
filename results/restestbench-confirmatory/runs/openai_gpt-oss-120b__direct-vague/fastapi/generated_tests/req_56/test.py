import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_reset_password_rejects_short_new_password():
    """
    The reset‑password endpoint must reject a new_password that is shorter than
    the allowed minimum (8 characters) with a 422 validation error.
    """
    reset_url = f"{BASE_URL}/api/v1/reset-password/"

    payload = {
        "token": "dummy-token",          # token value is irrelevant for length validation
        "new_password": "short7"         # exactly 7 characters
    }

    response = requests.post(reset_url, json=payload)

    # 1. HTTP status code must be 422
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # 2. Response body must follow HTTPValidationError schema
    data = response.json()
    assert isinstance(data, dict), "Response JSON should be an object"
    assert "detail" in data, "Response JSON must contain 'detail' field"
    assert isinstance(data["detail"], list), "'detail' must be a list"

    # 3. At least one validation error must refer to the 'new_password' field
    new_password_errors = [
        err for err in data["detail"]
        if isinstance(err, dict) and "loc" in err and "new_password" in err["loc"]
    ]
    assert new_password_errors, "No validation error for 'new_password' found in response"

    # 4. The error message should mention the minimum length requirement
    expected_msg_fragment = "ensure this value has at least 8 characters"
    assert any(
        expected_msg_fragment.lower() in err.get("msg", "").lower()
        for err in new_password_errors
    ), f"Expected an error message containing '{expected_msg_fragment}'"
