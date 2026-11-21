import pytest
import requests

BASE_URL = "http://localhost:8000"
NON_EXISTENT_EMAIL = "jVgQr@example.com"


def test_password_recovery_nonexistent_user():
    """
    Attempt to recover the password for a non‑existent user and verify that
    the API returns a 404 status code.
    """
    url = f"{BASE_URL}/api/v1/password-recovery/{NON_EXISTENT_EMAIL}"
    response = requests.post(url)

    # The API should indicate that the user does not exist with a 404 response.
    assert response.status_code == 404
