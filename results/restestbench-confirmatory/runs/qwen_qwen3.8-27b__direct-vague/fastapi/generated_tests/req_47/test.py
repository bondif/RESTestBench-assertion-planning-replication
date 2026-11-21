import pytest
import requests


def test_user_registration_rejects_password_with_7_characters():
    """
    Test that user registration rejects passwords with exactly 7 characters.
    The requirement states that passwords with 7 characters should be rejected.
    Based on the OpenAPI spec, the UserRegister schema has minLength: 8 for password,
    so a 7-character password should result in a 422 validation error.
    """
    base_url = "http://localhost:8000"
    endpoint = f"{base_url}/api/v1/users/signup"
    
    # A password with exactly 7 characters
    short_password = "1234567"  # 7 characters
    
    payload = {
        "email": "test_user_7char@example.com",
        "password": short_password,
        "full_name": "Test User 7Char"
    }
    
    response = requests.post(endpoint, json=payload)
    
    # The API should reject this with a 422 validation error
    assert response.status_code == 422, (
        f"Expected status code 422 for 7-character password, "
        f"but got {response.status_code}. Response: {response.text}"
    )
    
    # Verify the response contains validation error details
    response_data = response.json()
    assert "detail" in response_data, (
        f"Expected 'detail' field in 422 response, but got: {response_data}"
    )
    
    # Verify the error is related to the password field
    detail = response_data["detail"]
    assert isinstance(detail, list), (
        f"Expected 'detail' to be a list, but got {type(detail)}"
    )
    
    # Check that at least one error is about the password field
    password_errors = [
        error for error in detail 
        if "password" in str(error.get("loc", []))
    ]
    assert len(password_errors) > 0, (
        f"Expected at least one validation error for 'password' field, "
        f"but got errors: {detail}"
    )
    
    # Verify the error message indicates a minimum length issue
    for error in password_errors:
        msg = error.get("msg", "").lower()
        assert "string" in msg or "length" in msg or "min" in msg, (
            f"Expected error message to indicate minimum length constraint, "
            f"but got: {error.get('msg')}"
        )
