import pytest
import requests
import uuid


def test_update_user_as_admin_with_random_uuid_should_fail():
    """
    Test that updating a user as admin using a random UUID should fail.
    The admin user is admin@example.com / password123.
    We generate a random UUID that does not correspond to any existing user,
    so the update operation should fail (typically with 404 Not Found).
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Login as admin to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Step 2: Generate a random UUID that doesn't exist
    random_user_id = str(uuid.uuid4())
    
    # Step 3: Attempt to update the user with the random UUID
    update_url = f"{base_url}/api/v1/users/{random_user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    update_payload = {
        "full_name": "Updated Name",
        "email": "updated@example.com"
    }
    
    update_response = requests.patch(update_url, headers=headers, json=update_payload)
    
    # The update should fail because the user with the random UUID does not exist
    # Expected status code is 404 Not Found
    assert update_response.status_code == 404, f"Expected 404 Not Found, but got {update_response.status_code}: {update_response.text}"
    
    # Verify the response body contains an error message
    response_data = update_response.json()
    assert "detail" in response_data, "Response should contain a 'detail' field with error information"
    assert isinstance(response_data["detail"], str), "The 'detail' field should be a string"
    assert len(response_data["detail"]) > 0, "The 'detail' field should not be empty"
