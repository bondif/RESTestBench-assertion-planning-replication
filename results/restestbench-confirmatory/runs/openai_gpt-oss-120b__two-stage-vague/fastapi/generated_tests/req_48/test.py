import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_password_too_long():
    """
    Verify that registering a user with a password longer than the allowed maximum
    (128 characters) is rejected with a 422 response and that the validation error
    details indicate the password field exceeds the maximum length.
    """
    # Arrange: create a payload with a 129‑character password
    payload = {
        "email": "test@example.com",
        "password": "a" * 129,  # 129 characters
        "full_name": "Test User"
    }

    # Act: send the request to the signup endpoint
    response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
    )

    # Assert: HTTP 422 status code is returned
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # Assert: response body contains a validation error for the password field
    data = response.json()
    # The schema guarantees a "detail" list; ensure it exists
    assert "detail" in data and isinstance(data["detail"], list), "Missing or malformed 'detail' in response"

    # Look for an entry that references the password field and mentions length limits
    password_error_found = False
    for entry in data["detail"]:
        loc = entry.get("loc", [])
        msg = entry.get("msg", "").lower()
        # The location may be something like ["body", "password"] or similar
        if "password" in loc and ("maximum length" in msg or "at most" in msg or "ensure this value has at most" in msg):
            password_error_found = True
            break

    assert password_error_found, "No validation error indicating password exceeds maximum length was found"
