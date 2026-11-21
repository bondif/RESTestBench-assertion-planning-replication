import pytest
import requests


def test_signup_with_null_password_returns_422():
    """
    Test that registering a new user with a null password returns a 422 validation error.
    """
    base_url = "http://localhost:8000"
    endpoint = f"{base_url}/api/v1/users/signup"
    
    payload = {
        "email": "test62@example.com",
        "password": None,
        "full_name": "Test User"
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    response = requests.post(endpoint, json=payload, headers=headers)
    
    # Verify the response status is 422 (validation error)
    assert response.status_code == 422, f"Expected status code 422, but got {response.status_code}"
    
    # Verify the response body contains validation error details
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field for validation errors"
    
    # Verify the detail field is a list of validation errors
    assert isinstance(response_data["detail"], list), "'detail' should be a list of validation errors"
    assert len(response_data["detail"]) > 0, "There should be at least one validation error"
    
    # Verify each validation error has the expected structure
    for error in response_data["detail"]:
        assert "loc" in error, "Each validation error should have a 'loc' field"
        assert "msg" in error, "Each validation error should have a 'msg' field"
        assert "type" in error, "Each validation error should have a 'type' field"
        assert isinstance(error["loc"], list), "'loc' should be a list"
        assert isinstance(error["msg"], str), "'msg' should be a string"
        assert isinstance(error["type"], str), "'type' should be a string"
    
    # Verify that the error is specifically related to the password field
    password_errors = [
        error for error in response_data["detail"] 
        if "password" in error["loc"]
    ]
    assert len(password_errors) > 0, "There should be at least one validation error related to the password field"
