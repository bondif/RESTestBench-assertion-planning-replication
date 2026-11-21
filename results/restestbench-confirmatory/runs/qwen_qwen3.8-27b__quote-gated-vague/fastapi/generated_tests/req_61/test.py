import pytest
import requests


def test_user_registration_rejects_null_email():
    """
    Test that user registration rejects a null email.
    """
    url = "http://localhost:8000/api/v1/users/signup"
    payload = {
        "email": None,
        "password": "validpassword123",
        "full_name": "Test User"
    }
    
    response = requests.post(url, json=payload)
    
    # Assert that the request was rejected (not successful)
    assert response.status_code != 200, "User registration should reject null email."
    
    # Specifically, it should be a validation error
    assert response.status_code == 422, "Expected 422 Validation Error for null email."
    
    # Verify the response contains validation error details
    assert "detail" in response.json(), "Response should contain validation error details."
    assert isinstance(response.json()["detail"], list), "Validation errors should be a list."
    
    # Check that one of the errors is related to the email field
    email_errors = [
        error for error in response.json()["detail"] 
        if "email" in error.get("loc", [])
    ]
    assert len(email_errors) > 0, "There should be a validation error for the email field."
