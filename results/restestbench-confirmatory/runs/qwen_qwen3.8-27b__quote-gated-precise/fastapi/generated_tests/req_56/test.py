import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_reset_password_invalid_length_returns_422():
    """
    Test that resetting password with a 7-character password returns 422 validation error.
    """
    url = f"{BASE_URL}/api/v1/reset-password/"
    payload = {
        "token": "fake-token",
        "new_password": "1234567"  # Exactly 7 characters, below minimum of 8
    }
    
    response = requests.post(url, json=payload)
    
    # Assert the response status code is 422
    assert response.status_code == 422, f"Expected status code 422, but got {response.status_code}"
    
    # Verify the response body contains validation error details
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field for validation errors"
    assert isinstance(response_data["detail"], list), "'detail' field should be a list"
    assert len(response_data["detail"]) > 0, "Validation errors list should not be empty"
    
    # Check that at least one validation error is related to new_password
    new_password_errors = [
        error for error in response_data["detail"] 
        if "new_password" in error.get("loc", [])
    ]
    assert len(new_password_errors) > 0, "Should have validation error for new_password field"
