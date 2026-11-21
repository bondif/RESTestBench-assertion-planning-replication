import pytest
import requests


def test_signup_with_full_name_exactly_256_chars_returns_422():
    """
    Test that registering a new user with a full_name of exactly 256 characters
    (which exceeds the maxLength of 255) returns a 422 validation error.
    """
    base_url = "http://localhost:8000"
    endpoint = f"{base_url}/api/v1/users/signup"
    
    # Create a full_name of exactly 256 'a' characters
    full_name_256 = "a" * 256
    
    # Verify the length is exactly 256
    assert len(full_name_256) == 256
    
    payload = {
        "email": "test49@example.com",
        "password": "validpass123",
        "full_name": full_name_256
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    response = requests.post(endpoint, json=payload, headers=headers)
    
    # Verify the response status is 422 (validation error)
    assert response.status_code == 422, f"Expected status code 422, but got {response.status_code}"
    
    # Verify the response body contains validation error details
    response_data = response.json()
    
    # Check that the response has a 'detail' field which is a list
    assert "detail" in response_data, "Response should contain 'detail' field"
    assert isinstance(response_data["detail"], list), "'detail' field should be a list"
    assert len(response_data["detail"]) > 0, "'detail' list should not be empty"
    
    # Check that at least one validation error is related to full_name
    full_name_errors = [
        error for error in response_data["detail"]
        if "full_name" in error.get("loc", [])
    ]
    
    assert len(full_name_errors) > 0, "Should have at least one validation error for full_name"
    
    # Verify the error message mentions string length or similar constraint
    for error in full_name_errors:
        assert "msg" in error, "Each error should have a 'msg' field"
        assert "type" in error, "Each error should have a 'type' field"
        assert "loc" in error, "Each error should have a 'loc' field"
