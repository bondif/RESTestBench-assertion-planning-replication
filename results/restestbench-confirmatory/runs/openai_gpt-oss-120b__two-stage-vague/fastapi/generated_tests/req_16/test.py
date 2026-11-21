import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_password_recovery_nonexistent_user():
    """
    Recovering a password for a non‑existing user should be rejected.
    The API is expected to return a 422 (validation error) response.
    """
    # Use an email address that is syntactically valid but unlikely to exist.
    non_existing_email = "nonexistent_user_12345@example.com"

    # Construct the endpoint URL with the path parameter.
    url = f"{BASE_URL}/api/v1/password-recovery/{non_existing_email}"

    # Perform the POST request. No request body is required for this endpoint.
    response = requests.post(url)

    # The specification (and the planned assertion) says a 422 status code
    # indicates the recovery request is rejected for a non‑existing user.
    assert response.status_code == 422, (
        f"Expected status code 422 for non‑existing user, got {response.status_code}"
    )
