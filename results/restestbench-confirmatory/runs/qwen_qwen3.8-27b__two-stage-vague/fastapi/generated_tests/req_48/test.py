import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_signup_rejects_password_longer_than_128_chars():
    """
    Test that user registration rejects passwords longer than 128 characters.
    Specifically, test with exactly 129 characters.
    """
    # Create a password of exactly 129 characters
    long_password = "a" * 129
    
    # Prepare the request payload
    payload = {
        "email": "test_long_password@example.com",
        "password": long_password,
        "full_name": "Test User"
    }
    
    # Send the request
    response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload
    )
    
    # Assert that the response status code is 422
    assert response.status_code == 422, f"Expected 422 status code, but got {response.status_code}"
    
    # Parse the response body
    response_body = response.json()
    
    # Assert that the response contains a validation error detail indicating the password is too long
    assert "detail" in response_body, "Response body should contain 'detail' field"
    details = response_body["detail"]
    
    # Check that there's at least one validation error related to password length
    password_error_found = False
    for error in details:
        if "password" in str(error.get("loc", [])).lower():
            error_msg = error.get("msg", "").lower()
            if "too long" in error_msg or "max_length" in error_msg or "length" in error_msg:
                password_error_found = True
                break
    
    assert password_error_found, "Response should contain a validation error indicating the password is too long"
