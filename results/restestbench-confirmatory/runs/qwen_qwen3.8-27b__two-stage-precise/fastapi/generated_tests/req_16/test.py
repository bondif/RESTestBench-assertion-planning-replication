import pytest
import requests


def test_password_recovery_nonexistent_user_returns_404():
    """
    Test that attempting to recover the password for a non-existent user
    with the email 'jVgQr@example.com' returns an HTTP 404 status code.
    """
    base_url = "http://localhost:8000"
    email = "jVgQr@example.com"
    url = f"{base_url}/api/v1/password-recovery/{email}"

    response = requests.post(url)

    assert response.status_code == 404
