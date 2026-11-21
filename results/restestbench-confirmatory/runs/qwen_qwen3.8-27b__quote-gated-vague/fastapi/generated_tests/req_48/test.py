import requests
import pytest

BASE_URL = "http://localhost:8000"

def test_user_registration_rejects_password_longer_than_128_chars():
    """
    Test that user registration rejects passwords longer than 128 characters.
    Uses exactly 129 characters for the password.
    """
    # Create a password of exactly 129 characters
    long_password = "a" * 129
    
    # Verify the password length is exactly 129
    assert len(long_password) == 129, f"Password length should be 129, but got {len(long_password)}"
    
    # Prepare the registration payload
    payload = {
        "email": "test_long_password@example.com",
        "password": long_password,
        "full_name": "Test User"
    }
    
    # Send the registration request
    response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload
    )
    
    # The API should reject the registration with a 422 validation error
    # because the password exceeds the maximum allowed length
    assert response.status_code == 422, f"Expected status code 422, but got {response.status_code}"
    
    # Verify the response contains validation error details
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field for validation errors"
    assert isinstance(response_data["detail"], list), "'detail' field should be a list"
    assert len(response_data["detail"]) > 0, "There should be at least one validation error"
    
    # Check that one of the errors is related to the password field
    password_errors = [
        error for error in response_data["detail"] 
        if "password" in error.get("loc", [])
    ]
    assert len(password_errors) > 0, "There should be at least one validation error related to the password field"
