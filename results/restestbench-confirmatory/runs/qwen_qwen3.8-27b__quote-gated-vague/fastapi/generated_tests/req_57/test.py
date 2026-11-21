import pytest
import requests


def test_user_registration_rejects_invalid_email_format():
    """
    Test that user registration rejects invalid email format.
    """
    url = "http://localhost:8000/api/v1/users/signup"
    payload = {
        "email": "not-an-email",
        "password": "validpassword123",
        "full_name": "Test User"
    }
    
    response = requests.post(url, json=payload)
    
    # Assert that the registration was rejected (422 Validation Error)
    assert response.status_code == 422, f"Expected 422 for invalid email, got {response.status_code}"
    
    # Verify the response contains validation error details
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field for validation errors"
    assert isinstance(response_data["detail"], list), "'detail' should be a list of validation errors"
    assert len(response_data["detail"]) > 0, "Should have at least one validation error"
    
    # Check that the error is related to email field
    email_errors = [
        error for error in response_data["detail"] 
        if "email" in error.get("loc", [])
    ]
    assert len(email_errors) > 0, "Should have validation error for email field"
