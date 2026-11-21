import pytest
import requests


def test_create_todo_without_title_returns_validation_error():
    """
    Test that creating a todo without a title returns a 400 validation error.
    """
    base_url = "http://localhost:5000"
    
    # Step 1: Register a new user
    register_payload = {
        "email": "test_validation_user@example.com",
        "password": "TestPassword123!"
    }
    
    register_response = requests.post(
        f"{base_url}/users/register",
        json=register_payload
    )
    
    # If user already exists, try to login instead
    if register_response.status_code == 200:
        # User registered successfully, now login
        login_payload = {
            "email": "test_validation_user@example.com",
            "password": "TestPassword123!"
        }
        login_response = requests.post(
            f"{base_url}/users/login",
            json=login_payload
        )
        assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
        token_data = login_response.json()
        access_token = token_data["accessToken"]
    else:
        # User might already exist, try to login
        login_payload = {
            "email": "test_validation_user@example.com",
            "password": "TestPassword123!"
        }
        login_response = requests.post(
            f"{base_url}/users/login",
            json=login_payload
        )
        assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
        token_data = login_response.json()
        access_token = token_data["accessToken"]
    
    # Step 2: Try to create a todo without a title
    # The TodoItem schema requires "title", so sending an empty object or omitting title should fail
    todo_payload = {
        "isComplete": False
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    create_response = requests.post(
        f"{base_url}/todos",
        json=todo_payload,
        headers=headers
    )
    
    # Assert that the response is a 400 Bad Request
    assert create_response.status_code == 400, f"Expected status 400, but got {create_response.status_code}: {create_response.text}"
    
    # Assert that the response body contains validation error details
    response_data = create_response.json()
    
    # Check that the response has the expected structure for ValidationProblemDetails
    assert "errors" in response_data, f"Response should contain 'errors' field: {response_data}"
    assert isinstance(response_data["errors"], dict), f"'errors' should be a dictionary: {response_data}"
    
    # Check that there is an error related to the title field
    # The error key should be "title" or "Title" depending on the implementation
    error_keys = list(response_data["errors"].keys())
    title_error_found = any(key.lower() == "title" for key in error_keys)
    assert title_error_found, f"Expected an error for 'title' field, but got errors for: {error_keys}"
    
    # Check that the error for title is a list of strings
    for key in error_keys:
        if key.lower() == "title":
            assert isinstance(response_data["errors"][key], list), f"Error for 'title' should be a list: {response_data['errors'][key]}"
            assert len(response_data["errors"][key]) > 0, f"Error list for 'title' should not be empty"
            for error_msg in response_data["errors"][key]:
                assert isinstance(error_msg, str), f"Each error message should be a string: {error_msg}"
    
    # Optionally check status field if present
    if "status" in response_data:
        assert response_data["status"] == 400, f"Expected status 400 in response body, got {response_data['status']}"
