import pytest
import requests


def test_signup_rejects_invalid_email_format():
    """
    Test that user registration rejects invalid email format.
    """
    url = "http://localhost:8000/api/v1/users/signup"
    payload = {
        "email": "not-an-email",
        "password": "validpassword123",
        "full_name": "Test User"
    }
    
    response = requests.post(url, json=payload)
    
    # Assert 422 status code for invalid email format
    assert response.status_code == 422, f"Expected 422 status code, got {response.status_code}"
    
    # Assert response body contains 'detail' field indicating validation error
    response_data = response.json()
    assert "detail" in response_data, "Response body should contain a 'detail' field"
    assert isinstance(response_data["detail"], list), "'detail' field should be a list"
    assert len(response_data["detail"]) > 0, "'detail' field should not be empty"
