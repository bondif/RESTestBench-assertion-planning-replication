import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_reset_password_invalid_length_returns_422():
    """
    Test that resetting password with an invalid new_password length (7 chars)
    returns a 422 validation error with appropriate details.
    """
    url = f"{BASE_URL}/api/v1/reset-password/"
    payload = {
        "token": "fake-token",
        "new_password": "1234567"  # Exactly 7 characters, below minLength of 8
    }
    
    response = requests.post(url, json=payload)
    
    # Assertion 1: Status code should be 422
    assert response.status_code == 422, f"Expected status code 422, got {response.status_code}"
    
    # Parse response body
    body = response.json()
    
    # Assertion 2: Response body contains a 'detail' field that is a non-empty array
    assert "detail" in body, "Response body missing 'detail' field"
    detail = body["detail"]
    assert isinstance(detail, list), "'detail' field should be a list"
    assert len(detail) > 0, "'detail' field should be a non-empty array"
    
    # Assertion 3: Validation error includes an error object with 'loc' containing 'new_password'
    found_new_password_error = False
    for error in detail:
        if "loc" in error:
            loc = error["loc"]
            if isinstance(loc, list) and "new_password" in loc:
                found_new_password_error = True
                break
    
    assert found_new_password_error, "No validation error found with 'loc' containing 'new_password'"
