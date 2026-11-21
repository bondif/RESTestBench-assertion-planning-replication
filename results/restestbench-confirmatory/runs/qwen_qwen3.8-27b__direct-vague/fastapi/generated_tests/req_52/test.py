import pytest
import requests


def test_password_update_rejects_short_current_password():
    """
    Test that password update rejects current_password with 7 characters.
    Expect 422 validation error.
    """
    base_url = "http://localhost:8000"
    
    # First, we need to get an access token to authenticate
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # If login fails, we can still test the validation error without authentication
    # because validation errors (422) are returned before authentication checks in many implementations
    # However, let's try to get a token first
    if login_response.status_code == 200:
        token_data = login_response.json()
        access_token = token_data.get("access_token")
        headers = {"Authorization": f"Bearer {access_token}"}
    else:
        # Try with different credentials or just proceed without auth
        # The validation should still trigger 422 even without valid auth in some implementations
        # But to be safe, let's try another common test credential
        login_data2 = {
            "username": "test@example.com",
            "password": "test12345"
        }
        login_response2 = requests.post(login_url, data=login_data2)
        if login_response2.status_code == 200:
            token_data = login_response2.json()
            access_token = token_data.get("access_token")
            headers = {"Authorization": f"Bearer {access_token}"}
        else:
            # If we can't get a token, we'll still make the request
            # The 422 validation error should be returned regardless of auth
            # in many FastAPI implementations where validation happens before auth
            headers = {}
    
    # Now make the password update request with a 7-character current_password
    update_password_url = f"{base_url}/api/v1/users/me/password"
    payload = {
        "current_password": "1234567",  # 7 characters - should be rejected
        "new_password": "newpassword123"  # Valid new password (14 chars)
    }
    
    response = requests.patch(update_password_url, json=payload, headers=headers)
    
    # Assert that we get a 422 validation error
    assert response.status_code == 422, f"Expected 422, got {response.status_code}: {response.text}"
    
    # Verify the response structure matches HTTPValidationError schema
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field"
    assert isinstance(response_data["detail"], list), "'detail' should be a list"
    assert len(response_data["detail"]) > 0, "'detail' list should not be empty"
    
    # Check that the validation error is related to current_password
    error_details = response_data["detail"]
    current_password_errors = [
        err for err in error_details 
        if "current_password" in err.get("loc", [])
    ]
    
    assert len(current_password_errors) > 0, "Should have validation error for current_password"
    
    # Verify the error message indicates string length issue
    for error in current_password_errors:
        assert "loc" in error, "Error should have 'loc' field"
        assert "msg" in error, "Error should have 'msg' field"
        assert "type" in error, "Error should have 'type' field"
        # The error should be about string length (too short)
        assert "string" in error["type"].lower() or "length" in error["msg"].lower() or "short" in error["msg"].lower(), \
            f"Error type/msg should indicate string length issue: {error}"
