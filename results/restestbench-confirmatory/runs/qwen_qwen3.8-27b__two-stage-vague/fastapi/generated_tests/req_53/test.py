import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_item_creation_rejects_empty_title():
    # First, we need to get an access token to authenticate the request
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    
    # Structural precondition: we need a valid token to proceed
    assert login_response.status_code == 200, f"Failed to login: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Now, attempt to create an item with an empty title
    item_data = {
        "title": "",  # 0 characters
        "description": "Test item with empty title"
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_data,
        headers=headers
    )
    
    # Assertion 1: POST /api/v1/items/ with a title of 0 characters returns a 422 status code.
    assert response.status_code == 422, f"Expected 422 status code, got {response.status_code}"
    
    # Assertion 2: The response body contains a validation error detail indicating the title field is invalid.
    response_body = response.json()
    assert "detail" in response_body, "Response body missing 'detail' field"
    
    detail = response_body["detail"]
    assert isinstance(detail, list), "'detail' field should be a list"
    
    # Check that there's a validation error for the title field
    title_error_found = False
    for error in detail:
        loc = error.get("loc", [])
        if "title" in loc:
            title_error_found = True
            break
    
    assert title_error_found, "No validation error found for the 'title' field"
