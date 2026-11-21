import pytest
import requests


def test_password_recovery_nonexistent_user_returns_404():
    """
    Test that attempting to recover password for a non-existent user
    with email 'jVgQr@example.com' returns HTTP 404 status code.
    """
    base_url = "http://localhost:8000"
    email = "jVgQr@example.com"
    
    # Make the password recovery request
    response = requests.post(f"{base_url}/api/v1/password-recovery/{email}")
    
    # Verify the response status code is 404
    assert response.status_code == 404, (
        f"Expected status code 404 for non-existent user, "
        f"but got {response.status_code}. "
        f"Response body: {response.text}"
    )
