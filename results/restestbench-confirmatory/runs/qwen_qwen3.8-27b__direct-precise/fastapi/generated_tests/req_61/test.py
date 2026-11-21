import pytest
import requests


def test_signup_with_null_email_returns_422():
    """
    Test that registering a new user with email set to null returns a 422 validation error.
    """
    base_url = "http://localhost:8000"
    endpoint = f"{base_url}/api/v1/users/signup"
    
    # Prepare the request payload with email set to null
    payload = {
        "email": None,
        "password": "validpass123",
        "full_name": "Test User"
    }
    
    # Make the POST request
    response = requests.post(endpoint, json=payload)
    
    # Verify the response status is 422 (validation error)
    assert response.status_code == 422, f"Expected status code 422, but got {response.status_code}"
    
    # Verify the response body contains validation error details
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field for validation errors"
    
    # Verify the detail field is a list of validation errors
    assert isinstance(response_data["detail"], list), "'detail' should be a list of validation errors"
    assert len(response_data["detail"]) > 0, "There should be at least one validation error"
    
    # Verify that at least one error is related to the email field
    email_errors = [
        error for error in response_data["detail"] 
        if "email" in error.get("loc", [])
    ]
    assert len(email_errors) > 0, "There should be at least one validation error related to the email field"
