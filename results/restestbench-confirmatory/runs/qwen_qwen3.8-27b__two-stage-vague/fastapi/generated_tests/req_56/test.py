import pytest
import requests


def test_password_reset_rejects_short_new_password():
    """
    Test that password reset rejects new_password with 7 characters with a 422 validation error.
    """
    base_url = "http://localhost:8000"
    url = f"{base_url}/api/v1/reset-password/"
    
    # Prepare request payload with a 7-character new_password
    payload = {
        "token": "test-token",
        "new_password": "1234567"  # 7 characters, should be rejected
    }
    
    # Make the POST request
    response = requests.post(url, json=payload)
    
    # Assert 422 status code
    assert response.status_code == 422, f"Expected 422 status code, got {response.status_code}"
    
    # Parse response body
    response_body = response.json()
    
    # Assert 'detail' array exists and has at least one validation error
    assert "detail" in response_body, "Response body missing 'detail' field"
    detail = response_body["detail"]
    assert isinstance(detail, list), "'detail' field should be a list"
    assert len(detail) >= 1, "'detail' array should contain at least one validation error"
    
    # Assert the validation error identifies 'new_password' as the location
    found_new_password_error = False
    for error in detail:
        loc = error.get("loc", [])
        if "new_password" in loc:
            found_new_password_error = True
            break
    
    assert found_new_password_error, "No validation error found for 'new_password' field"
