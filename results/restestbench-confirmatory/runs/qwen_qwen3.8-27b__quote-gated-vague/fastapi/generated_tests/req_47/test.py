import requests
import pytest

BASE_URL = "http://localhost:8000"

def test_user_registration_rejects_short_password():
    """
    Test that user registration rejects passwords with 7 characters.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    
    # A 7-character password should be rejected
    payload = {
        "email": "test_short_password@example.com",
        "password": "1234567",  # 7 characters
        "full_name": "Test User"
    }
    
    response = requests.post(url, json=payload)
    
    # The API should reject this with a 422 validation error
    assert response.status_code == 422, f"Expected 422 for 7-character password, got {response.status_code}"
    
    # Verify the response contains validation error details
    assert "detail" in response.json(), "Response should contain validation error details"
    assert isinstance(response.json()["detail"], list), "Validation errors should be a list"
    assert len(response.json()["detail"]) > 0, "Should have at least one validation error"
    
    # Check that the error is related to the password field
    error_details = response.json()["detail"]
    password_errors = [
        error for error in error_details 
        if "password" in str(error.get("loc", []))
    ]
    assert len(password_errors) > 0, "Should have a validation error for the password field"
