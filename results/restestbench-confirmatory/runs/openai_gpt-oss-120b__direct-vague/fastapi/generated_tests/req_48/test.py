import uuid

import pytest
import requests


@pytest.mark.parametrize(
    "email,password,full_name",
    [
        (
            f"test_{uuid.uuid4().hex[:8]}@example.com",
            "a" * 129,  # 129 characters, exceeds the allowed limit
            "Test User",
        )
    ],
)
def test_register_password_too_long(email: str, password: str, full_name: str) -> None:
    """
    Verify that the registration endpoint rejects a password longer than the allowed maximum
    (expected to be 128 characters). The API should respond with HTTP 422 and include a
    validation error for the password field.
    """
    url = "http://localhost:8000/api/v1/users/signup"
    payload = {"email": email, "password": password, "full_name": full_name}

    response = requests.post(url, json=payload)

    # The request must be rejected with a validation error
    assert response.status_code == 422, f"Unexpected status code: {response.status_code}"

    # Response must be JSON with a 'detail' field describing validation errors
    try:
        data = response.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")

    assert isinstance(data, dict), "Response JSON is not an object"
    assert "detail" in data, "Response JSON missing 'detail' key"
    detail = data["detail"]
    assert isinstance(detail, list), "'detail' should be a list of errors"

    # At least one error should point to the password field
    password_errors = [
        err for err in detail if isinstance(err, dict) and "loc" in err and "password" in err["loc"]
    ]
    assert password_errors, "Expected a validation error for the 'password' field"
