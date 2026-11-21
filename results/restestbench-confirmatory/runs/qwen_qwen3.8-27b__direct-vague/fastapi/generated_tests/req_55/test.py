import pytest
import requests


def test_item_creation_rejects_description_with_exact_256_characters():
    """
    Test that item creation rejects a description with exactly 256 characters.
    The requirement states that description should be rejected if it has exactly 256 characters.
    Based on the OpenAPI spec, the description field has maxLength of 255, so 256 characters should be rejected.
    """
    base_url = "http://localhost:8000"
    
    # First, we need to get an access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # If login fails with 401 or 400, try with different credentials or handle appropriately
    # For this test, we assume the standard test credentials work
    if login_response.status_code != 200:
        # Try alternative common test credentials
        login_data_alt = {
            "username": "test@example.com",
            "password": "test12345"
        }
        login_response = requests.post(login_url, data=login_data_alt)
    
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Prepare headers with the access token
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Create a description with exactly 256 characters
    description_256 = "a" * 256
    assert len(description_256) == 256, "Description must be exactly 256 characters"
    
    # Prepare the item creation payload
    item_payload = {
        "title": "Test Item",
        "description": description_256
    }
    
    # Send the request to create an item
    create_item_url = f"{base_url}/api/v1/items/"
    response = requests.post(create_item_url, json=item_payload, headers=headers)
    
    # The API should reject this with a 422 validation error
    assert response.status_code == 422, f"Expected 422 status code, but got {response.status_code}. Response: {response.text}"
    
    # Verify the response contains validation error details
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field for validation errors"
    
    # Verify that the error is related to the description field
    detail = response_data["detail"]
    assert isinstance(detail, list), "Detail should be a list of validation errors"
    
    # Check that at least one error is related to the description field
    description_errors = [
        error for error in detail 
        if "description" in error.get("loc", [])
    ]
    
    assert len(description_errors) > 0, f"Expected validation error for 'description' field, but got: {detail}"
    
    # Verify the error message indicates a length constraint violation
    for error in description_errors:
        assert "string" in error.get("type", "").lower() or "length" in error.get("msg", "").lower() or "max" in error.get("msg", "").lower(), \
            f"Expected error type related to string length constraint, but got: {error}"
