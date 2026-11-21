import pytest
import requests


def test_signup_with_invalid_email_returns_422():
    """
    Test that registering a new user with an invalid email format
    returns a 422 validation error.
    """
    base_url = "http://localhost:8000"
    endpoint = f"{base_url}/api/v1/users/signup"
    
    payload = {
        "email": "not-an-email",
        "password": "validpass123",
        "full_name": "Test User"
    }
    
    response = requests.post(endpoint, json=payload)
    
    # Verify status code is 422 (validation error)
    assert response.status_code == 422, f"Expected status code 422, but got {response.status_code}"
    
    # Verify response body structure
    response_data = response.json()
    
    # Check that the response contains a 'detail' key
    assert "detail" in response_data, "Response should contain a 'detail' key"
    
    # Check that detail is a list
    assert isinstance(response_data["detail"], list), "'detail' should be a list"
    
    # Check that there is at least one validation error
    assert len(response_data["detail"]) > 0, "Should have at least one validation error"
    
    # Check the structure of the first validation error
    first_error = response_data["detail"][0]
    assert "loc" in first_error, "Validation error should contain 'loc'"
    assert "msg" in first_error, "Validation error should contain 'msg'"
    assert "type" in first_error, "Validation error should contain 'type'"
    
    # Verify that the error is related to the email field
    assert "email" in first_error["loc"], f"Error location should include 'email', got {first_error['loc']}"
