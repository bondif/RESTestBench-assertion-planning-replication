import pytest
import requests


def test_get_item_by_id_rejects_invalid_uuid():
    """
    Test that getting an item by ID rejects an invalid UUID format.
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
    
    # If login fails, we can't proceed with authenticated request
    if login_response.status_code != 200:
        pytest.fail(f"Failed to login: {login_response.status_code} - {login_response.text}")
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    
    if not access_token:
        pytest.fail("No access token in login response")
    
    # Now make the request with invalid UUID
    invalid_id = "not-a-uuid"
    item_url = f"{base_url}/api/v1/items/{invalid_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    response = requests.get(item_url, headers=headers)
    
    # The API should reject the invalid UUID format with a 422 validation error
    assert response.status_code == 422, f"Expected 422 for invalid UUID, got {response.status_code}"
    
    # Verify the response contains validation error details
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field for validation error"
    assert isinstance(response_data["detail"], list), "'detail' should be a list of validation errors"
    assert len(response_data["detail"]) > 0, "Should have at least one validation error"
    
    # Check that the error is related to the path parameter 'id'
    error_details = response_data["detail"]
    has_id_error = any(
        "id" in str(error.get("loc", [])) for error in error_details
    )
    assert has_id_error, "Validation error should be related to the 'id' path parameter"
