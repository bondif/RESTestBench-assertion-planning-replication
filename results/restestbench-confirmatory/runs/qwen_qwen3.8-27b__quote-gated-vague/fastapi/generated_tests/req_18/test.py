import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_reset_password_with_invalid_token_is_rejected():
    """
    Test that a password reset request with an invalid reset token is rejected.
    """
    url = f"{BASE_URL}/api/v1/reset-password/"
    payload = {
        "token": "invalid-reset-token",
        "new_password": "NewPassword123!"
    }
    
    response = requests.post(url, json=payload)
    
    # The reset should be rejected, so we expect a non-2xx status code
    # Common rejection codes are 400 (Bad Request) or 404 (Not Found)
    assert response.status_code >= 400, f"Expected rejection (4xx/5xx), but got {response.status_code}"
    
    # Specifically, it should not be a success (2xx)
    assert response.status_code not in [200, 201, 202, 204], "Password reset with invalid token should not succeed"
