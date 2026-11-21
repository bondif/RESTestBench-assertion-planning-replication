import pytest
import requests


def test_user_registration_rejects_full_name_with_exact_256_characters():
    """
    Test that user registration rejects full_name with exactly 256 characters.
    
    The requirement states that full_name should be rejected when it has exactly 256 characters.
    Based on the OpenAPI spec, the UserRegister schema has full_name with maxLength: 255,
    so a 256-character string should be rejected with a 422 validation error.
    """
    base_url = "http://localhost:8000"
    endpoint = f"{base_url}/api/v1/users/signup"
    
    # Create a full_name with exactly 256 characters
    full_name_256 = "a" * 256
    
    # Verify the length is exactly 256
    assert len(full_name_256) == 256, f"Expected 256 characters, got {len(full_name_256)}"
    
    # Prepare the registration payload
    payload = {
        "email": "test_256char@example.com",
        "password": "testpass123",
        "full_name": full_name_256
    }
    
    # Send the registration request
    response = requests.post(endpoint, json=payload)
    
    # The API should reject this with a 422 validation error
    assert response.status_code == 422, (
        f"Expected status code 422 for full_name with 256 characters, "
        f"but got {response.status_code}. Response: {response.text}"
    )
    
    # Verify the response contains validation error details
    response_data = response.json()
    assert "detail" in response_data, (
        f"Expected 'detail' field in 422 response, but got: {response_data}"
    )
    
    # Verify the error is related to full_name
    detail = response_data["detail"]
    assert isinstance(detail, list), f"Expected 'detail' to be a list, got {type(detail)}"
    
    # Check that at least one error is related to full_name
    full_name_errors = [
        error for error in detail 
        if "full_name" in error.get("loc", [])
    ]
    
    assert len(full_name_errors) > 0, (
        f"Expected at least one validation error for 'full_name', "
        f"but got errors: {detail}"
    )
    
    # Verify the error message indicates a length constraint violation
    for error in full_name_errors:
        assert "msg" in error, f"Expected 'msg' field in error, got: {error}"
        assert "type" in error, f"Expected 'type' field in error, got: {error}"
        # The error should be related to string length
        error_type = error.get("type", "")
        assert "string" in error_type.lower() or "length" in error_type.lower() or "too_long" in error_type.lower(), (
            f"Expected error type related to string length, got: {error_type}"
        )
