import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def test_create_todo_with_empty_or_missing_title_returns_400():
    """
    Test that creating a todo with an empty or missing title field returns
    a 400 Bad Request with a validation error indicating 'The Title field is required.'
    """
    # Generate unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    email = f"test_{unique_id}@example.com"
    password = "TestPassword123!"

    # Step 1: Register a new user
    register_payload = {
        "email": email,
        "password": password
    }
    register_response = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload
    )
    assert register_response.status_code == 200, (
        f"Registration failed with status {register_response.status_code}: {register_response.text}"
    )

    # Step 2: Login to get access token
    login_payload = {
        "email": email,
        "password": password
    }
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload
    )
    assert login_response.status_code == 200, (
        f"Login failed with status {login_response.status_code}: {login_response.text}"
    )

    login_data = login_response.json()
    assert "accessToken" in login_data, "Login response does not contain 'accessToken'"
    access_token = login_data["accessToken"]
    assert access_token, "Access token is empty"

    # Step 3: Call POST /todos with an empty title field
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # Test with empty title
    empty_title_payload = {
        "title": "",
        "isComplete": False
    }
    response_empty = requests.post(
        f"{BASE_URL}/todos",
        json=empty_title_payload,
        headers=headers
    )
    assert response_empty.status_code == 400, (
        f"Expected 400 for empty title, got {response_empty.status_code}: {response_empty.text}"
    )

    # Verify response body contains validation error
    response_body = response_empty.json()
    assert "errors" in response_body, "Response body does not contain 'errors' field"
    errors = response_body["errors"]
    
    # Check that the error message indicates 'The Title field is required.'
    # The error could be under "title" or "Title" key
    title_errors = None
    for key in errors:
        if key.lower() == "title":
            title_errors = errors[key]
            break
    
    assert title_errors is not None, (
        f"No error found for 'title' field. Errors: {errors}"
    )
    
    # Check that one of the error messages contains the required text
    error_messages = " ".join(title_errors).lower()
    assert "the title field is required" in error_messages or "title field is required" in error_messages, (
        f"Error message does not indicate 'The Title field is required.'. Got: {title_errors}"
    )

    # Step 4: Also test with missing title field
    missing_title_payload = {
        "isComplete": False
    }
    response_missing = requests.post(
        f"{BASE_URL}/todos",
        json=missing_title_payload,
        headers=headers
    )
    assert response_missing.status_code == 400, (
        f"Expected 400 for missing title, got {response_missing.status_code}: {response_missing.text}"
    )

    # Verify response body contains validation error for missing title
    response_body_missing = response_missing.json()
    assert "errors" in response_body_missing, "Response body does not contain 'errors' field"
    errors_missing = response_body_missing["errors"]
    
    title_errors_missing = None
    for key in errors_missing:
        if key.lower() == "title":
            title_errors_missing = errors_missing[key]
            break
    
    assert title_errors_missing is not None, (
        f"No error found for 'title' field in missing title case. Errors: {errors_missing}"
    )
    
    error_messages_missing = " ".join(title_errors_missing).lower()
    assert "the title field is required" in error_messages_missing or "title field is required" in error_messages_missing, (
        f"Error message does not indicate 'The Title field is required.' for missing title. Got: {title_errors_missing}"
    )
