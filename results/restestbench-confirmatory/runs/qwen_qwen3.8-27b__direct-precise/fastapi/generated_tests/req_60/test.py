import pytest
import requests


def test_invalid_uuid_returns_422():
    base_url = "http://localhost:8000"
    
    # Step 1: Register a new user
    signup_url = f"{base_url}/api/v1/users/signup"
    signup_payload = {
        "email": "test60@example.com",
        "password": "validpass123"
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    
    # The signup might return 200 if successful, or 400/422 if user already exists
    # We'll proceed with login regardless, as the user should exist after this step
    # If signup fails with 400 (user already exists), that's fine for our test
    
    # Step 2: Login to get token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "test60@example.com",
        "password": "validpass123"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response missing access_token"
    access_token = token_data["access_token"]
    
    # Step 3: Attempt to GET /api/v1/items/not-a-uuid (invalid UUID format)
    items_url = f"{base_url}/api/v1/items/not-a-uuid"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    get_response = requests.get(items_url, headers=headers)
    
    # Step 4: Verify the response status is 422 (validation error)
    assert get_response.status_code == 422, f"Expected status 422, got {get_response.status_code}: {get_response.text}"
    
    # Verify the response body contains validation error details
    response_json = get_response.json()
    assert "detail" in response_json, "Response missing 'detail' field"
    assert isinstance(response_json["detail"], list), "'detail' should be a list"
    assert len(response_json["detail"]) > 0, "'detail' list should not be empty"
    
    # Verify the validation error is about the path parameter
    error_detail = response_json["detail"][0]
    assert "loc" in error_detail, "Validation error missing 'loc' field"
    assert "msg" in error_detail, "Validation error missing 'msg' field"
    assert "type" in error_detail, "Validation error missing 'type' field"
    
    # The location should reference the path parameter 'id'
    assert "id" in error_detail["loc"], f"Expected 'id' in error location, got {error_detail['loc']}"
