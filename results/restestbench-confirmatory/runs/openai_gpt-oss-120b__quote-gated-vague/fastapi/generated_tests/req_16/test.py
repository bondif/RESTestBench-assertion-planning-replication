import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_password_recovery_rejects_non_existing_user():
    """
    Recovering a password for a non‑existing user should be rejected.
    """
    # Choose an email address that is highly unlikely to exist in the system.
    non_existing_email = "nonexistent_user_12345@example.com"

    # The password recovery endpoint is defined as:
    # POST /api/v1/password-recovery/{email}
    url = f"{BASE_URL}/api/v1/password-recovery/{non_existing_email}"

    # No request body is required for this endpoint.
    response = requests.post(url)

    # The requirement states that the operation must be rejected.
    # The OpenAPI spec does not define a specific error code for this case,
    # but a rejection implies the response should not be a successful 200.
    assert response.status_code != 200, (
        f"Expected a non‑200 response for a non‑existing user, got {response.status_code}"
    )
