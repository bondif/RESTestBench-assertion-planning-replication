import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_password_reset_rejects_short_new_password():
    """
    Test that the password reset endpoint rejects a new_password of 7 characters with a 422 status code.
    """
    url = f"{BASE_URL}/api/v1/reset-password/"
    
    # According to the OpenAPI spec, NewPassword requires 'token' and 'new_password'
    # new_password has minLength: 8, so 7 characters should trigger a validation error
    payload = {
        "token": "dummy-token",
        "new_password": "1234567"  # 7 characters, below minLength of 8
    }
    
    response = requests.post(url, json=payload)
    
    # Assert the specific behavior from planned_assertions
    assert response.status_code == 422, f"Expected 422 status code, but got {response.status_code}"
