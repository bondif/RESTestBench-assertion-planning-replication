import pytest
import requests


def test_get_user_with_invalid_uuid_returns_422():
    """
    Test that GET /api/v1/users/not-a-uuid (invalid UUID format) returns 422 validation error.
    First login as superuser to get a valid token, then make the request with the invalid UUID.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Login as superuser to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    # Parse the token from the response
    token_data = login_response.json()
    assert "access_token" in token_data, f"Login response missing 'access_token': {token_data}"
    access_token = token_data["access_token"]
    assert isinstance(access_token, str) and len(access_token) > 0, "Access token should be a non-empty string"
    
    # Step 2: Attempt to GET /api/v1/users/not-a-uuid (invalid UUID format)
    invalid_uuid = "not-a-uuid"
    user_url = f"{base_url}/api/v1/users/{invalid_uuid}"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    response = requests.get(user_url, headers=headers)
    
    # Step 3: Verify the response status is 422 (validation error)
    assert response.status_code == 422, f"Expected status 422 for invalid UUID, but got {response.status_code}: {response.text}"
    
    # Verify the response body contains validation error details
    response_data = response.json()
    assert "detail" in response_data, f"Response missing 'detail' field: {response_data}"
    assert isinstance(response_data["detail"], list), f"'detail' should be a list, got {type(response_data['detail'])}"
    assert len(response_data["detail"]) > 0, "Validation error detail list should not be empty"
    
    # Verify the validation error is related to the user_id path parameter
    detail = response_data["detail"][0]
    assert "loc" in detail, f"Validation error missing 'loc' field: {detail}"
    assert "msg" in detail, f"Validation error missing 'msg' field: {detail}"
    assert "type" in detail, f"Validation error missing 'type' field: {detail}"
    
    # The location should reference the path parameter user_id
    loc = detail["loc"]
    assert isinstance(loc, list), f"'loc' should be a list, got {type(loc)}"
    # Check that the error is about the path parameter
    assert any("user_id" in str(item) for item in loc), f"Expected 'user_id' in location {loc}"
