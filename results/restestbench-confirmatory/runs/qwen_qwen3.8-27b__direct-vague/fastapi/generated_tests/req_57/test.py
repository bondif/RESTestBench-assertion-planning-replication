import pytest
import requests


def test_user_registration_rejects_invalid_email_format():
    """
    Test that user registration rejects invalid email format.
    Uses 'not-an-email' as the email string.
    """
    base_url = "http://localhost:8000"
    endpoint = f"{base_url}/api/v1/users/signup"
    
    # Invalid email format
    invalid_email = "not-an-email"
    
    # Valid password (meets minLength 8, maxLength 40)
    valid_password = "testpass123"
    
    # Prepare the request body
    payload = {
        "email": invalid_email,
        "password": valid_password,
        "full_name": "Test User"
    }
    
    # Make the POST request
    response = requests.post(endpoint, json=payload)
    
    # The API should reject the invalid email with a 422 validation error
    assert response.status_code == 422, f"Expected status code 422, but got {response.status_code}"
    
    # Verify the response structure matches HTTPValidationError schema
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field"
    
    # detail should be a list of validation errors
    assert isinstance(response_data["detail"], list), "'detail' should be a list"
    assert len(response_data["detail"]) > 0, "There should be at least one validation error"
    
    # Check that at least one error is related to the email field
    email_errors = [
        error for error in response_data["detail"]
        if "email" in error.get("loc", [])
    ]
    assert len(email_errors) > 0, "There should be at least one validation error for the email field"
    
    # Verify the error structure for the email field
    for error in email_errors:
        assert "loc" in error, "Each error should have a 'loc' field"
        assert "msg" in error, "Each error should have a 'msg' field"
        assert "type" in error, "Each error should have a 'type' field"
        assert isinstance(error["loc"], list), "'loc' should be a list"
        assert isinstance(error["msg"], str), "'msg' should be a string"
        assert isinstance(error["type"], str), "'type' should be a string"
