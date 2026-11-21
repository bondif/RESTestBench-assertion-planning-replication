import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_reset_password_invalid_token():
    """
    Verify that providing an invalid reset token to the password reset endpoint
    results in a 422 Validation Error and does not return a success message.
    """
    url = f"{BASE_URL}/api/v1/reset-password/"
    payload = {
        "token": "invalid-token",          # deliberately invalid
        "new_password": "ValidPass123!"    # meets length requirements (8-40 chars)
    }

    response = requests.post(url, json=payload)

    # Assertion 1: the endpoint should reject the request with a 422 status code
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # Assertion 2: the response body must not contain a success \"message\" field
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert "message" not in data, "Response should not contain a success 'message' field"
