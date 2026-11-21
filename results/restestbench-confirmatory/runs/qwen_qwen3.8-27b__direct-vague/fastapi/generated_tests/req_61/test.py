import pytest
import requests


def test_user_registration_rejects_null_email():
    """
    Test that user registration rejects null email.
    The API should return a 422 validation error when email is set to null.
    """
    base_url = "http://localhost:8000"
    endpoint = f"{base_url}/api/v1/users/signup"
    
    # Prepare the request body with email set to null
    payload = {
        "email": None,
        "password": "testpassword123",
        "full_name": "Test User"
    }
    
    # Make the POST request
    response = requests.post(endpoint, json=payload)
    
    # Assert that the response status code is 422 (Validation Error)
    assert response.status_code == 422, f"Expected status code 422, but got {response.status_code}"
    
    # Parse the response JSON
    response_data = response.json()
    
    # Assert that the response contains a 'detail' key with validation errors
    assert "detail" in response_data, "Response should contain 'detail' key with validation errors"
    
    # Assert that detail is a list
    assert isinstance(response_data["detail"], list), "'detail' should be a list"
    
    # Assert that there is at least one validation error
    assert len(response_data["detail"]) > 0, "There should be at least one validation error"
    
    # Find the validation error related to email
    email_error_found = False
    for error in response_data["detail"]:
        # Check if the error location includes 'email'
        if "email" in error.get("loc", []):
            email_error_found = True
            # Assert that the error message is a string
            assert isinstance(error.get("msg"), str), "Error message should be a string"
            # Assert that the error type is a string
            assert isinstance(error.get("type"), str), "Error type should be a string"
            break
    
    # Assert that we found an email-related validation error
    assert email_error_found, "Should have found a validation error related to email"
