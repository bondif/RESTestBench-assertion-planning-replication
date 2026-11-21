import pytest
import requests


def test_get_item_by_invalid_uuid_rejected():
    """
    Test that getting an item by ID rejects invalid UUID format.
    Uses 'not-a-uuid' as the invalid ID string.
    """
    base_url = "http://localhost:8000"
    
    # First, we need to get an access token to authenticate
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # If login fails, try with a different common test credential
    if login_response.status_code != 200:
        login_data = {
            "username": "test@example.com",
            "password": "test12345"
        }
        login_response = requests.post(login_url, data=login_data)
    
    # If still failing, we can't proceed with authenticated request
    # But the requirement is about UUID validation which should happen before auth check
    # In FastAPI, path parameter validation happens before dependency resolution
    # So even without valid auth, an invalid UUID should return 422
    
    # Now make the request with invalid UUID
    invalid_id = "not-a-uuid"
    item_url = f"{base_url}/api/v1/items/{invalid_id}"
    
    headers = {}
    if login_response.status_code == 200:
        token = login_response.json().get("access_token")
        if token:
            headers["Authorization"] = f"Bearer {token}"
    
    response = requests.get(item_url, headers=headers)
    
    # The API should reject the invalid UUID with a 422 validation error
    assert response.status_code == 422, f"Expected 422 for invalid UUID, got {response.status_code}"
    
    # Verify the response body contains validation error details
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field for validation errors"
    
    # The detail should be a list of validation errors
    detail = response_data["detail"]
    assert isinstance(detail, list), "Detail should be a list of validation errors"
    assert len(detail) > 0, "Detail list should not be empty"
    
    # Check that at least one error is related to the 'id' path parameter
    id_errors = [err for err in detail if "id" in err.get("loc", [])]
    assert len(id_errors) > 0, "Should have validation error for 'id' parameter"
    
    # Verify the error message mentions UUID or invalid format
    error_msg = id_errors[0].get("msg", "").lower()
    assert "uuid" in error_msg or "invalid" in error_msg or "format" in error_msg, \
        f"Error message should mention UUID validation, got: {error_msg}"
