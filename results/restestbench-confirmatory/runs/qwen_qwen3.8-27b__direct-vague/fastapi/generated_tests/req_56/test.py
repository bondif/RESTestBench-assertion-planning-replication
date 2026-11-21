import pytest
import requests


def test_password_reset_rejects_short_password():
    """
    Test that password reset endpoint rejects new_password with 7 characters
    with a 422 validation error.
    """
    base_url = "http://localhost:8000"
    reset_password_url = f"{base_url}/api/v1/reset-password/"
    
    # Prepare request body with a 7-character password (should be rejected)
    payload = {
        "token": "test-token-12345",
        "new_password": "1234567"  # 7 characters, below minimum of 8
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    # Make the request
    response = requests.post(reset_password_url, json=payload, headers=headers)
    
    # Assert that the response status code is 422 (Validation Error)
    assert response.status_code == 422, f"Expected status code 422, but got {response.status_code}"
    
    # Parse the response body
    response_data = response.json()
    
    # Assert that the response contains a 'detail' field
    assert "detail" in response_data, "Response should contain a 'detail' field"
    
    # Assert that detail is a list
    assert isinstance(response_data["detail"], list), "'detail' should be a list"
    
    # Assert that there is at least one validation error
    assert len(response_data["detail"]) > 0, "Should have at least one validation error"
    
    # Find the validation error related to new_password
    new_password_error = None
    for error in response_data["detail"]:
        if "loc" in error and "new_password" in error["loc"]:
            new_password_error = error
            break
    
    # Assert that we found a validation error for new_password
    assert new_password_error is not None, "Should have a validation error for 'new_password'"
    
    # Assert that the error message indicates a minimum length issue
    assert "msg" in new_password_error, "Validation error should contain a 'msg' field"
    assert "type" in new_password_error, "Validation error should contain a 'type' field"
    
    # The error type should be related to string length
    assert "string" in new_password_error["type"].lower() or "length" in new_password_error["type"].lower(), \
        f"Error type should relate to string length, got: {new_password_error['type']}"
