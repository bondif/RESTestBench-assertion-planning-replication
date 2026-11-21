import pytest
import requests


def test_create_item_with_null_title_returns_422():
    base_url = "http://localhost:8000"
    
    # Step 1: Register a new user
    signup_url = f"{base_url}/api/v1/users/signup"
    signup_payload = {
        "email": "test63@example.com",
        "password": "validpass123"
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    
    # The signup might return 200 if successful, or 400/422 if user already exists
    # We'll proceed with login regardless, as the user should exist after this step
    # If signup fails because user exists, that's fine - we can still login
    
    # Step 2: Login to get token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "test63@example.com",
        "password": "validpass123"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response missing access_token"
    access_token = token_data["access_token"]
    
    # Step 3: Attempt to create item with title set to null
    create_item_url = f"{base_url}/api/v1/items/"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    item_payload = {
        "title": None,
        "description": "Test description"
    }
    create_item_response = requests.post(create_item_url, json=item_payload, headers=headers)
    
    # Step 4: Verify the response status is 422 (validation error)
    assert create_item_response.status_code == 422, f"Expected status 422, got {create_item_response.status_code}: {create_item_response.text}"
    
    # Verify the response body contains validation error details
    response_json = create_item_response.json()
    assert "detail" in response_json, "Response missing 'detail' field"
    assert isinstance(response_json["detail"], list), "'detail' should be a list"
    assert len(response_json["detail"]) > 0, "Validation error details should not be empty"
    
    # Verify the validation error is related to the title field
    error_details = response_json["detail"]
    title_error_found = False
    for error in error_details:
        assert "loc" in error, "Error detail missing 'loc' field"
        assert "msg" in error, "Error detail missing 'msg' field"
        assert "type" in error, "Error detail missing 'type' field"
        # Check if any error is related to title
        if "title" in error["loc"]:
            title_error_found = True
            break
    
    assert title_error_found, f"Expected validation error for 'title' field, got: {error_details}"
