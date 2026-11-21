import pytest
import requests
import uuid
import time


def test_register_user_with_existing_email_rejected():
    """
    Test that registering a user with an existing email gets rejected.
    
    Steps:
    1. Register a new user with a unique email
    2. Attempt to register another user with the same email
    3. Verify the second registration is rejected (non-200 status code)
    """
    base_url = "http://localhost:8000"
    
    # Generate a unique email to avoid conflicts with existing data
    unique_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    password = "TestPass123!"
    full_name = "Test User"
    
    # Step 1: Register the first user
    register_url = f"{base_url}/api/v1/users/signup"
    payload = {
        "email": unique_email,
        "password": password,
        "full_name": full_name
    }
    
    response = requests.post(register_url, json=payload)
    
    # The first registration should succeed
    assert response.status_code == 200, f"First registration failed with status {response.status_code}: {response.text}"
    
    # Verify the response structure
    data = response.json()
    assert "email" in data, "Response should contain email field"
    assert data["email"] == unique_email, f"Email mismatch: expected {unique_email}, got {data['email']}"
    assert "id" in data, "Response should contain id field"
    
    # Step 2: Attempt to register a second user with the same email
    payload_duplicate = {
        "email": unique_email,
        "password": password,
        "full_name": "Another Test User"
    }
    
    response_duplicate = requests.post(register_url, json=payload_duplicate)
    
    # The duplicate registration should be rejected
    # Common rejection status codes: 400 (Bad Request), 409 (Conflict), 422 (Unprocessable Entity)
    assert response_duplicate.status_code != 200, \
        f"Duplicate registration should be rejected, but got status {response_duplicate.status_code}"
    
    # More specifically, it should be a client error (4xx)
    assert 400 <= response_duplicate.status_code < 500, \
        f"Expected a 4xx client error for duplicate email, got {response_duplicate.status_code}"
    
    # Verify the response contains an error detail
    if response_duplicate.status_code == 422:
        # FastAPI validation error format
        error_data = response_duplicate.json()
        assert "detail" in error_data, "422 response should contain 'detail' field"
        assert isinstance(error_data["detail"], list), "'detail' should be a list"
        assert len(error_data["detail"]) > 0, "'detail' list should not be empty"
    else:
        # For other 4xx errors, check that there's some error information
        try:
            error_data = response_duplicate.json()
            # Should have some form of error message
            assert "detail" in error_data or "message" in error_data or "error" in error_data, \
                f"Response should contain error information, got: {error_data}"
        except ValueError:
            # If response is not JSON, just verify it's not a success
            pass
    
    # Step 3: Verify the original user still exists by checking via login
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": unique_email,
        "password": password
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, \
        f"Login with original user should succeed, got status {login_response.status_code}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response should contain access_token"
    assert token_data["access_token"], "access_token should not be empty"
