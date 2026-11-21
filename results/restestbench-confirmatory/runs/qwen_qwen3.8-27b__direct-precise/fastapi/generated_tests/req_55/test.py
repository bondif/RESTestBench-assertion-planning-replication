import pytest
import requests


def test_item_description_exceeds_max_length_returns_422():
    base_url = "http://localhost:8000"
    
    # Step 1: Register a new user
    signup_url = f"{base_url}/api/v1/users/signup"
    signup_payload = {
        "email": "test55@example.com",
        "password": "validpass123"
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    
    # The user might already exist, so we accept 200 or 400/409 (conflict)
    # But for the test to proceed, we need to be able to login
    # If signup fails because user exists, that's okay, we can still login
    
    # Step 2: Login to get token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "test55@example.com",
        "password": "validpass123"
    }
    login_response = requests.post(login_url, data=login_data)
    
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response missing access_token"
    access_token = token_data["access_token"]
    
    # Step 3: Attempt to create item with description of exactly 256 characters
    create_item_url = f"{base_url}/api/v1/items/"
    description_256 = "a" * 256  # Exactly 256 'a' characters
    item_payload = {
        "title": "Valid Title",
        "description": description_256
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
    
    # Check that the error is related to the description field
    error_details = response_json["detail"]
    description_error_found = False
    for error in error_details:
        loc = error.get("loc", [])
        if "description" in loc:
            description_error_found = True
            break
    
    assert description_error_found, f"Expected validation error for 'description' field, got: {error_details}"
