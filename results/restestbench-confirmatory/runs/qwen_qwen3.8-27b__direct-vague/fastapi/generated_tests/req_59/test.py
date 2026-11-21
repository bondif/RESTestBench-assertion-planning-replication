import pytest
import requests


def test_get_user_by_id_rejects_invalid_uuid():
    """
    Test that getting a user by ID rejects an invalid UUID format.
    Uses 'not-a-uuid' as the invalid UUID string.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Login to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response missing 'access_token'"
    access_token = token_data["access_token"]
    
    # Step 2: Try to get user with invalid UUID
    invalid_uuid = "not-a-uuid"
    user_url = f"{base_url}/api/v1/users/{invalid_uuid}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    response = requests.get(user_url, headers=headers)
    
    # The API should reject the invalid UUID with a 422 validation error
    assert response.status_code == 422, f"Expected 422 for invalid UUID, got {response.status_code}: {response.text}"
    
    # Verify the response structure matches HTTPValidationError schema
    response_data = response.json()
    assert "detail" in response_data, "Response missing 'detail' field"
    assert isinstance(response_data["detail"], list), "'detail' should be a list"
    assert len(response_data["detail"]) > 0, "'detail' list should not be empty"
    
    # Check that the validation error is related to the user_id path parameter
    error_details = response_data["detail"]
    found_user_id_error = False
    for error in error_details:
        assert "loc" in error, "Error missing 'loc' field"
        assert "msg" in error, "Error missing 'msg' field"
        assert "type" in error, "Error missing 'type' field"
        
        # Check if this error is about the user_id path parameter
        if "user_id" in error["loc"]:
            found_user_id_error = True
            # The error should indicate a UUID validation issue
            assert "uuid" in error["msg"].lower() or "uuid" in error["type"].lower(), \
                f"Expected UUID validation error, got: {error['msg']} (type: {error['type']})"
    
    assert found_user_id_error, f"No validation error found for 'user_id' in response: {response_data}"
