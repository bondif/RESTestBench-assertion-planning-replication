import requests
import pytest


def test_user_registration_rejects_null_password():
    """
    Test that user registration rejects a null password.
    """
    url = "http://localhost:8000/api/v1/users/signup"
    payload = {
        "email": "test@example.com",
        "password": None,
        "full_name": "Test User"
    }
    
    response = requests.post(url, json=payload)
    
    # Assert 422 status code
    assert response.status_code == 422, f"Expected 422 status code, got {response.status_code}"
    
    # Assert validation error detail indicating password field is invalid
    response_data = response.json()
    assert "detail" in response_data, "Response body should contain 'detail' field"
    
    detail = response_data["detail"]
    assert isinstance(detail, list), "Detail should be a list"
    
    # Check that there's a validation error for the password field
    password_error_found = False
    for error in detail:
        loc = error.get("loc", [])
        if "password" in loc:
            password_error_found = True
            break
    
    assert password_error_found, "Validation error should indicate the password field is invalid"
