import pytest
import requests


def test_user_registration_rejects_null_password():
    """
    Test that user registration rejects a null password.
    """
    url = "http://localhost:8000/api/v1/users/signup"
    payload = {
        "email": "test_null_password@example.com",
        "password": None,
        "full_name": "Test User"
    }
    
    response = requests.post(url, json=payload)
    
    # Assert that the registration is rejected (not successful)
    assert response.status_code != 200, "User registration should reject null password"
    
    # Specifically, it should be a validation error
    assert response.status_code == 422, "Expected 422 validation error for null password"
    
    # Verify the response contains validation error details
    assert "detail" in response.json(), "Response should contain validation error details"
    assert isinstance(response.json()["detail"], list), "Validation errors should be a list"
    assert len(response.json()["detail"]) > 0, "Should have at least one validation error"
    
    # Check that one of the errors is related to the password field
    password_errors = [
        error for error in response.json()["detail"] 
        if "password" in error.get("loc", [])
    ]
    assert len(password_errors) > 0, "Should have a validation error for password field"
