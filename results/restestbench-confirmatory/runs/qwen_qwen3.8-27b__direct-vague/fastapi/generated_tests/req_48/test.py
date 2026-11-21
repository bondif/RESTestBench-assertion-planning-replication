import pytest
import requests


def test_user_registration_rejects_password_longer_than_128_chars():
    """
    Test that user registration rejects passwords longer than 128 characters.
    We test with exactly 129 characters.
    """
    base_url = "http://localhost:8000"
    signup_url = f"{base_url}/api/v1/users/signup"
    
    # Create a password that is exactly 129 characters long
    long_password = "a" * 129
    
    # Prepare the registration payload
    payload = {
        "email": "test_long_password@example.com",
        "password": long_password,
        "full_name": "Test User"
    }
    
    # Send the registration request
    response = requests.post(signup_url, json=payload)
    
    # The API should reject this with a 422 validation error
    # because the password exceeds the maximum length
    assert response.status_code == 422, (
        f"Expected status code 422 for password longer than 128 chars, "
        f"but got {response.status_code}. Response: {response.text}"
    )
    
    # Verify the response contains validation error details
    response_data = response.json()
    assert "detail" in response_data, (
        f"Expected 'detail' field in validation error response, "
        f"but got: {response_data}"
    )
    
    # Verify that the error is related to the password field
    detail = response_data["detail"]
    assert isinstance(detail, list), (
        f"Expected 'detail' to be a list, but got {type(detail)}"
    )
    
    # Check that at least one error is related to the password field
    password_errors = [
        error for error in detail 
        if "password" in str(error.get("loc", []))
    ]
    
    assert len(password_errors) > 0, (
        f"Expected at least one validation error related to 'password' field, "
        f"but got: {detail}"
    )
    
    # Verify the error message indicates a length constraint violation
    for error in password_errors:
        error_type = error.get("type", "")
        error_msg = error.get("msg", "")
        # The error should be related to string length
        assert "string" in error_type.lower() or "length" in error_msg.lower() or "too long" in error_msg.lower(), (
            f"Expected error type or message to indicate length constraint, "
            f"but got type='{error_type}', msg='{error_msg}'"
        )
