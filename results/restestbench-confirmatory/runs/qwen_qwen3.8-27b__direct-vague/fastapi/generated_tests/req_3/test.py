import pytest
import requests
import uuid


def test_login_and_read_non_existent_item():
    """
    Test that after logging in, attempting to read a non-existent item
    returns a 404 Not Found response.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Log in to get an access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Response does not contain access_token"
    assert token_data["access_token"], "Access token is empty"
    
    access_token = token_data["access_token"]
    
    # Step 2: Attempt to read a non-existent item
    # Generate a random UUID that is very unlikely to exist
    non_existent_item_id = str(uuid.uuid4())
    item_url = f"{base_url}/api/v1/items/{non_existent_item_id}"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    item_response = requests.get(item_url, headers=headers)
    
    # Verify that a 404 Not Found response is returned
    assert item_response.status_code == 404, f"Expected 404 for non-existent item, but got {item_response.status_code}: {item_response.text}"
    
    # Verify the response body contains an appropriate error message
    response_json = item_response.json()
    assert "detail" in response_json, "Response does not contain 'detail' field"
    assert isinstance(response_json["detail"], str), "'detail' field should be a string"
    assert "not found" in response_json["detail"].lower() or "not found" in str(response_json).lower(), \
        f"Response detail should indicate item not found, got: {response_json['detail']}"
