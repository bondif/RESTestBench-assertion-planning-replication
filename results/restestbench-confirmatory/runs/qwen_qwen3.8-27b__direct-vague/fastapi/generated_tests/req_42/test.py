import pytest
import requests
import uuid


def test_delete_non_existing_user_rejected():
    """
    Verify that attempting to delete a non-existing user gets rejected.
    Admin credentials: (admin@example.com / password123)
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
    
    # Step 2: Generate a random UUID that is very unlikely to exist
    non_existing_user_id = str(uuid.uuid4())
    
    # Step 3: Attempt to delete the non-existing user
    delete_url = f"{base_url}/api/v1/users/{non_existing_user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    delete_response = requests.delete(delete_url, headers=headers)
    
    # The deletion should be rejected - typically with 404 Not Found
    # Some APIs might return 400 or 403, but 404 is the most standard for non-existing resources
    assert delete_response.status_code == 404, (
        f"Expected 404 Not Found when deleting non-existing user, "
        f"but got {delete_response.status_code}: {delete_response.text}"
    )
    
    # Verify the response body contains an error message
    response_json = delete_response.json()
    assert "detail" in response_json, "Response should contain a 'detail' field with error information"
    assert isinstance(response_json["detail"], str), "The 'detail' field should be a string"
    assert len(response_json["detail"]) > 0, "The error detail message should not be empty"
