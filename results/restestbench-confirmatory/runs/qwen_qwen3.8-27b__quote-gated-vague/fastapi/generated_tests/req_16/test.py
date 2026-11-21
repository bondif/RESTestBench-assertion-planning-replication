import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_password_recovery_non_existing_user_rejected():
    """
    Test that recovering a password for a non-existing user is rejected.
    """
    # Use a clearly non-existing email address
    non_existing_email = "non.existing.user@example.com"
    
    url = f"{BASE_URL}/api/v1/password-recovery/{non_existing_email}"
    
    # Make the password recovery request
    response = requests.post(url)
    
    # The requirement states that recovering a password for a non-existing user gets rejected.
    # This means the response should NOT be a successful 200 response.
    # Typically, this would be a 404 (Not Found) or similar error status.
    # We assert that the status code is not 200, indicating rejection.
    assert response.status_code != 200, f"Expected rejection for non-existing user, but got status {response.status_code}"
