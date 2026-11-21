import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_item_creation_rejects_null_title():
    # First, get an access token
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Now try to create an item with null title
    item_data = {
        "title": None,
        "description": "Test description"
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
    
    # Assertion 1: Should return 422 status code
    assert response.status_code == 422, f"Expected 422 status code, got {response.status_code}"
    
    # Assertion 2: Response body should contain a 'detail' array with at least one validation error object
    response_body = response.json()
    assert "detail" in response_body, "Response body should contain 'detail' key"
    assert isinstance(response_body["detail"], list), "'detail' should be a list"
    assert len(response_body["detail"]) >= 1, "'detail' array should contain at least one validation error"
    
    # Assertion 3: The validation error should have a 'loc' array containing 'body' and 'title'
    validation_errors = response_body["detail"]
    found_title_error = False
    for error in validation_errors:
        assert "loc" in error, "Validation error should contain 'loc' key"
        loc = error["loc"]
        assert isinstance(loc, list), "'loc' should be a list"
        if "body" in loc and "title" in loc:
            found_title_error = True
            break
    
    assert found_title_error, "Should find a validation error with 'loc' containing 'body' and 'title'"
