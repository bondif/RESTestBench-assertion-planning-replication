import pytest
import requests


def test_reset_password_with_short_password_returns_422():
    """
    Test that resetting password with a token and a new_password of exactly 7 characters
    (which is below the minimum length of 8) returns a 422 validation error.
    
    The NewPassword schema requires:
    - token: string (required)
    - new_password: string with minLength=8, maxLength=40 (required)
    
    Since '1234567' is 7 characters, it violates the minLength constraint,
    so the API should return 422 before even checking the token validity.
    """
    base_url = "http://localhost:8000"
    endpoint = f"{base_url}/api/v1/reset-password/"
    
    payload = {
        "token": "fake-token",
        "new_password": "1234567"  # Exactly 7 characters, below minLength of 8
    }
    
    response = requests.post(endpoint, json=payload)
    
    # Verify the response status is 422 (validation error)
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    # Verify the response body contains validation error details
    response_data = response.json()
    
    # The response should have a 'detail' key with a list of validation errors
    assert "detail" in response_data, "Response should contain 'detail' key"
    assert isinstance(response_data["detail"], list), "'detail' should be a list"
    assert len(response_data["detail"]) > 0, "There should be at least one validation error"
    
    # Find the validation error related to new_password
    new_password_errors = [
        error for error in response_data["detail"]
        if "new_password" in error.get("loc", [])
    ]
    
    assert len(new_password_errors) > 0, "Should have a validation error for new_password"
    
    # Verify the error is about string length (too short)
    error = new_password_errors[0]
    assert error["type"] == "string_too_short", f"Expected error type 'string_too_short', got '{error['type']}'"
    assert "at least 8" in error["msg"].lower() or "8" in error["msg"], \
        f"Error message should mention minimum length of 8, got: '{error['msg']}'"
