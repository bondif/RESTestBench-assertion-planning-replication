import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def test_register_user_success():
    """
    Register a user with valid credentials and verify the operation succeeds.
    """
    register_url = f"{BASE_URL}/users/register"

    # Generate a unique email address for the test run
    unique_email = f"testuser_{uuid.uuid4().hex[:12]}@example.com"
    payload = {
        "email": unique_email,
        "password": "StrongP@ssw0rd!"
    }

    response = requests.post(register_url, json=payload, timeout=5)

    # Assert that the request succeeded with the expected status code
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"

    # The specification does not define a response body for a successful registration.
    # Ensure that the response body is either empty or a valid JSON object.
    if response.content:
        try:
            json_body = response.json()
            assert isinstance(json_body, dict), "Response JSON should be an object"
        except ValueError:
            pytest.fail("Response body is not valid JSON")
