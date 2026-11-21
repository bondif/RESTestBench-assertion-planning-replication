import uuid

import pytest
import requests


@pytest.mark.parametrize(
    "full_name_length, expected_status, expected_error_field",
    [
        (256, 422, "full_name"),
    ],
)
def test_register_user_full_name_length_validation(full_name_length, expected_status, expected_error_field):
    """
    Verify that the user registration endpoint rejects a full_name that exceeds the allowed length.
    The OpenAPI spec defines a maximum length of 255 characters for full_name.
    """
    base_url = "http://localhost:8000"
    endpoint = "/api/v1/users/signup"
    url = f"{base_url}{endpoint}"

    payload = {
        "email": f"{uuid.uuid4()}@example.com",
        "password": "Password123",  # meets min 8 / max 40 requirements
        "full_name": "a" * full_name_length,
    }

    response = requests.post(url, json=payload)

    # Status code must match the expected validation error code
    assert response.status_code == expected_status, f"Expected status {expected_status}, got {response.status_code}"

    # Response must be a JSON object containing a 'detail' list
    json_body = response.json()
    assert isinstance(json_body, dict), "Response body is not a JSON object"
    assert "detail" in json_body, "Response JSON does not contain 'detail' key"
    assert isinstance(json_body["detail"], list), "'detail' field is not a list"

    # There must be at least one validation error entry for the full_name field
    error_entries = [
        err for err in json_body["detail"]
        if isinstance(err, dict) and expected_error_field in err.get("loc", [])
    ]
    assert error_entries, f"No validation error found for field '{expected_error_field}'"

    # The error message should indicate a max length violation
    error_msg = error_entries[0].get("msg", "").lower()
    assert (
        "at most 255 characters" in error_msg
        or "ensure this value has at most 255 characters" in error_msg
        or "max length" in error_msg
    ), f"Unexpected error message for max length violation: '{error_msg}'"
