import pytest
import requests

BASE_URL = "http://localhost:8000"
SIGNUP_ENDPOINT = f"{BASE_URL}/api/v1/users/signup"


def test_signup_null_password():
    """
    Verify that registering a user with a null password is rejected.
    Expected outcome:
      - HTTP 422 response.
      - Response body contains a ValidationError entry that references the 'password' field.
    """
    payload = {
        "email": "test-null-password@example.com",
        "password": None,  # Intentionally null to trigger validation error
    }

    response = requests.post(SIGNUP_ENDPOINT, json=payload)

    # Assertion 1: Must receive a 422 Validation Error status code
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"

    # Assertion 2: Response body must include a ValidationError for the 'password' field
    resp_json = response.json()
    assert "detail" in resp_json, "Response JSON does not contain 'detail' key"
    detail = resp_json["detail"]
    assert isinstance(detail, list), "'detail' should be a list"

    # Look for an entry that mentions the 'password' field
    password_error_found = any(
        "password" in entry.get("loc", []) for entry in detail if isinstance(entry, dict)
    )
    assert password_error_found, "No ValidationError entry for the 'password' field found in response"
