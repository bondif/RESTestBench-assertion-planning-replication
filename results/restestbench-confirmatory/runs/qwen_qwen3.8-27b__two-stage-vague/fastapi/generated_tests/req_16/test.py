import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_password_recovery_non_existing_user_rejected():
    """
    Test that recovering a password for a non-existing user gets rejected.
    """
    # Use a non-existing email address
    non_existing_email = "non.existing.user@example.com"
    url = f"{BASE_URL}/api/v1/password-recovery/{non_existing_email}"

    response = requests.post(url)

    # Assert that the response is not 200
    assert response.status_code != 200, (
        f"Expected non-200 status code for non-existing user, but got {response.status_code}"
    )

    # Assert that the response is a 4xx or 5xx status code
    assert 400 <= response.status_code < 600, (
        f"Expected 4xx or 5xx status code for non-existing user, but got {response.status_code}"
    )
