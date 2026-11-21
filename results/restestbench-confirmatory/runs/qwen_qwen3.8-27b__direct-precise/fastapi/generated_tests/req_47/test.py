import pytest
import requests


def test_signup_with_short_password_returns_422():
    """
    Test that registering a new user with a password of exactly 7 characters
    (which is below the minimum length of 8) returns a 422 validation error.
    """
    base_url = "http://localhost:8000"
    endpoint = f"{base_url}/api/v1/users/signup"
    
    payload = {
        "email": "test47@example.com",
        "password": "1234567",  # Exactly 7 characters, below minimum of 8
        "full_name": "Test User"
    }
    
    response = requests.post(endpoint, json=payload)
    
    # Verify the response status is 422 (validation error)
    assert response.status_code == 422, f"Expected status code 422, but got {response.status_code}"
    
    # Verify the response body contains validation error details
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field for validation errors"
    
    # Verify the detail field is a list of validation errors
    assert isinstance(response_data["detail"], list), "'detail' should be a list of validation errors"
    assert len(response_data["detail"]) > 0, "There should be at least one validation error"
    
    # Verify that at least one error is related to the password field
    password_errors = [
        error for error in response_data["detail"] 
        if "password" in error.get("loc", [])
    ]
    assert len(password_errors) > 0, "There should be at least one validation error for the password field"
    
    # Verify the password error message indicates a minimum length issue
    for error in password_errors:
        assert "min_length" in error.get("type", "") or "too short" in error.get("msg", "").lower(), \
            f"Password error should indicate minimum length violation, got: {error}"
