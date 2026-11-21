import pytest
import requests


def test_item_title_max_length_validation():
    base_url = "http://localhost:8000"
    
    # Step 1: Register a new user
    signup_url = f"{base_url}/api/v1/users/signup"
    signup_payload = {
        "email": "test54@example.com",
        "password": "validpass123"
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    
    # The user might already exist, so we accept 200 or 400/409
    # But for the test to proceed, we need to be able to login
    # If signup fails because user exists, that's okay, we can still login
    
    # Step 2: Login to get token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "test54@example.com",
        "password": "validpass123"
    }
    login_response = requests.post(login_url, data=login_data)
    
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response missing access_token"
    access_token = token_data["access_token"]
    
    # Step 3: Attempt to create item with title of exactly 256 characters
    create_item_url = f"{base_url}/api/v1/items/"
    long_title = "a" * 256  # Exactly 256 'a' characters
    item_payload = {
        "title": long_title,
        "description": "Test description"
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    create_response = requests.post(create_item_url, json=item_payload, headers=headers)
    
    # Step 4: Verify the response status is 422 (validation error)
    assert create_response.status_code == 422, f"Expected status 422 but got {create_response.status_code}: {create_response.text}"
    
    # Verify the response body contains validation error details
    response_json = create_response.json()
    assert "detail" in response_json, "Response missing 'detail' field"
    assert isinstance(response_json["detail"], list), "'detail' should be a list"
    assert len(response_json["detail"]) > 0, "Validation error list should not be empty"
    
    # Check that the error is related to the title field
    error_details = response_json["detail"]
    title_error_found = False
    for error in error_details:
        if "loc" in error and "title" in error["loc"]:
            title_error_found = True
            break
    
    assert title_error_found, f"Expected validation error for 'title' field, got: {error_details}"
