import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_delete_nonexistent_user_returns_404():
    """
    Test that deleting a user with a non-existent UUID returns 404 with 'User not found' detail.
    """
    # Step 1: Authenticate as superuser to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Step 2: Generate a random UUID for a non-existent user
    random_user_id = str(uuid.uuid4())
    
    # Step 3: Attempt to delete the non-existent user
    delete_url = f"{BASE_URL}/api/v1/users/{random_user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    delete_response = requests.delete(delete_url, headers=headers)
    
    # Step 4: Verify response status is 404
    assert delete_response.status_code == 404, f"Expected status 404, got {delete_response.status_code}: {delete_response.text}"
    
    # Step 5: Verify response JSON body contains 'detail' field equal to 'User not found'
    response_json = delete_response.json()
    assert "detail" in response_json, f"'detail' field not found in response: {response_json}"
    assert response_json["detail"] == "User not found", f"Expected 'User not found', got '{response_json['detail']}'"
