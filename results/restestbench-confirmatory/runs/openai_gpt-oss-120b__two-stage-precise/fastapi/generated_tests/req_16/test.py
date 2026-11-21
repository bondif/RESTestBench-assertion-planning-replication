import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_password_recovery_nonexistent_user():
    """
    Attempt to recover the password for a non‑existent user and verify that
    the API returns HTTP 404.
    """
    email = "jVgQr@example.com"
    url = f"{BASE_URL}/api/v1/password-recovery/{email}"

    response = requests.post(url)

    # The requirement expects a 404 status code for a non‑existent user.
    assert response.status_code == 404
