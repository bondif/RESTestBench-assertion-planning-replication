import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def test_delete_non_existing_item_reports_not_found():
    # Step 1: Login to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Step 2: Attempt to delete a non-existing item
    # Generate a random UUID that is highly unlikely to exist
    non_existing_id = str(uuid.uuid4())
    delete_url = f"{BASE_URL}/api/v1/items/{non_existing_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    delete_response = requests.delete(delete_url, headers=headers)
    
    # Step 3: Assert that the API reports 'Item not found'
    # The requirement states: "confirm the API reports 'Item not found'"
    # Typically, this means a 404 status code and/or a message containing "Item not found"
    # Since the planned assertion is about the API reporting 'Item not found', we check for this in the response.
    
    # Check status code is 404 (Not Found)
    assert delete_response.status_code == 404, f"Expected status 404, got {delete_response.status_code}"
    
    # Check that the response body contains the message 'Item not found'
    # The response might be JSON with a 'detail' or 'message' field
    try:
        response_json = delete_response.json()
        # Check common fields for the error message
        detail = response_json.get("detail", "")
        message = response_json.get("message", "")
        
        # The message could be in 'detail' or 'message'
        assert "Item not found" in detail or "Item not found" in message, \
            f"Expected 'Item not found' in response, got: {response_json}"
    except ValueError:
        # If response is not JSON, check the text
        assert "Item not found" in delete_response.text, \
            f"Expected 'Item not found' in response text, got: {delete_response.text}"
