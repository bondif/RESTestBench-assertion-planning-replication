import pytest
import requests


def test_user_registration_rejects_null_password():
    """
    Test that user registration rejects a null password.
    The API should return a 422 validation error when password is set to null.
    """
    base_url = "http://localhost:8000"
    endpoint = f"{base_url}/api/v1/users/signup"
    
    # Prepare the request body with password set to null
    payload = {
        "email": "test_null_password@example.com",
        "password": None,  # This is the null password we're testing
        "full_name": "Test User"
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    # Make the POST request
    response = requests.post(endpoint, json=payload, headers=headers)
    
    # The API should reject this with a 422 validation error
    assert response.status_code == 422, f"Expected 422 status code, but got {response.status_code}"
    
    # Verify the response structure matches HTTPValidationError schema
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field"
    assert isinstance(response_data["detail"], list), "'detail' should be a list"
    assert len(response_data["detail"]) > 0, "'detail' list should not be empty"
    
    # Verify that at least one validation error is related to the password field
    password_errors = [
        error for error in response_data["detail"]
        if "password" in error.get("loc", [])
    ]
    assert len(password_errors) > 0, "Should have at least one validation error for password field"
    
    # Verify the error structure for password validation
    for error in password_errors:
        assert "loc" in error, "Error should contain 'loc' field"
        assert "msg" in error, "Error should contain 'msg' field"
        assert "type" in error, "Error should contain 'type' field"
        assert isinstance(error["loc"], list), "'loc' should be a list"
        assert isinstance(error["msg"], str), "'msg' should be a string"
        assert isinstance(error["type"], str), "'type' should be a string"
