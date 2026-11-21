import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_signup_rejects_full_name_256_chars():
    """
    Test that user registration rejects a full_name with exactly 256 characters.
    """
    # Create a full_name with exactly 256 characters
    full_name_256 = "a" * 256
    
    # Prepare the request payload
    payload = {
        "email": "test_user_256@example.com",
        "password": "validpassword123",
        "full_name": full_name_256
    }
    
    # Send the POST request to the signup endpoint
    response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload
    )
    
    # Assert that the response status code is 422 (Validation Error)
    assert response.status_code == 422, f"Expected 422 status code, but got {response.status_code}"
    
    # Parse the response body
    response_body = response.json()
    
    # Assert that the response contains validation error details
    assert "detail" in response_body, "Response body should contain 'detail' field"
    
    # Check that the validation errors indicate the full_name field is invalid
    detail = response_body["detail"]
    assert isinstance(detail, list), "Detail should be a list of validation errors"
    
    # Find the error related to full_name
    full_name_error_found = False
    for error in detail:
        loc = error.get("loc", [])
        if "full_name" in loc:
            full_name_error_found = True
            break
    
    assert full_name_error_found, "Validation errors should include an error for the full_name field"
