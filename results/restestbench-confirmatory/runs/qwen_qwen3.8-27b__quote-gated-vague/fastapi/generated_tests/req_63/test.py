import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_item_creation_rejects_null_title():
    """
    Test that item creation rejects a null title.
    """
    # First, we need to get an access token to authenticate the request.
    # We'll use the login endpoint with dummy credentials.
    # Note: In a real scenario, you would use valid credentials.
    # For this test, we assume the server is running and we can get a token.
    # If the server requires specific setup, this might need adjustment.
    
    # Attempt to login to get a token
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    
    # If login fails, we cannot proceed with authenticated requests.
    # However, the requirement is about validation, which might happen before auth check in some frameworks,
    # but typically auth is checked first. Let's assume we can get a token.
    # If the server is not set up with these credentials, this test will fail at login.
    # To make the test robust against credential issues while still testing the validation logic,
    # we might need to handle the case where we can't get a token.
    # But the prompt says "Do not contact the service during generation", implying the test should be runnable.
    # Let's assume standard FastAPI full-stack template credentials or that the test environment provides them.
    
    if login_response.status_code != 200:
        # If we can't login, we can't test the authenticated endpoint properly.
        # However, sometimes validation errors (422) are returned even without auth if the middleware order allows it,
        # but usually 401/403 comes first.
        # Let's try to proceed if we get a token.
        pytest.fail(f"Could not obtain access token. Status: {login_response.status_code}, Body: {login_response.text}")

    token = login_response.json().get("access_token")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # Now, attempt to create an item with a null title
    item_data = {
        "title": None,
        "description": "Test description"
    }

    create_response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_data,
        headers=headers
    )

    # The requirement states that item creation should reject null title.
    # This typically results in a 422 Unprocessable Entity status code in FastAPI/Pydantic.
    assert create_response.status_code == 422, f"Expected 422 status code, but got {create_response.status_code}. Body: {create_response.text}"
    
    # Optionally, we can check the response body to ensure it's a validation error
    response_json = create_response.json()
    assert "detail" in response_json, "Response should contain 'detail' field for validation errors"
    assert isinstance(response_json["detail"], list), "'detail' should be a list of validation errors"
    
    # Check if any of the validation errors relate to the 'title' field
    title_errors = [
        error for error in response_json["detail"] 
        if "title" in error.get("loc", [])
    ]
    assert len(title_errors) > 0, "Expected a validation error for the 'title' field"
