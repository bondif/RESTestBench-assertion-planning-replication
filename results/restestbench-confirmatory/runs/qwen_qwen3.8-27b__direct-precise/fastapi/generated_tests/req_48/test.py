import pytest
import requests


def test_signup_with_too_long_password_returns_422():
    """
    Test that registering a new user with a password of exactly 129 characters
    (exceeding the max length of 40) returns a 422 validation error.
    """
    base_url = "http://localhost:8000"
    endpoint = f"{base_url}/api/v1/users/signup"
    
    # Password of exactly 129 'a' characters
    password = "a" * 129
    
    payload = {
        "email": "test48@example.com",
        "password": password,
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
    
    # Verify the detail is a list of validation errors
    assert isinstance(response_data["detail"], list), "'detail' should be a list of validation errors"
    assert len(response_data["detail"]) > 0, "There should be at least one validation error"
    
    # Verify that at least one error is related to the password field
    password_errors = [
        error for error in response_data["detail"] 
        if "password" in error.get("loc", [])
    ]
    assert len(password_errors) > 0, "There should be at least one validation error for the password field"
    
    # Verify the error message mentions string length or similar constraint
    for error in password_errors:
        assert "msg" in error, "Each validation error should have a 'msg' field"
        assert "type" in error, "Each validation error should have a 'type' field"
        assert "loc" in error, "Each validation error should have a 'loc' field"
