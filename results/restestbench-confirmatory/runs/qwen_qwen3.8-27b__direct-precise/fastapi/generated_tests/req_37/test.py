import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_update_nonexistent_user_returns_404():
    """
    Test that updating a non-existent user with a superuser token returns 404
    with the correct detail message.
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
    
    # Step 2: Generate a new UUID that does not exist in the system
    nonexistent_user_id = str(uuid.uuid4())
    
    # Step 3: Attempt to update the non-existent user
    update_url = f"{BASE_URL}/api/v1/users/{nonexistent_user_id}"
    update_payload = {
        "full_name": "Updated_full_name"
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    update_response = requests.patch(update_url, json=update_payload, headers=headers)
    
    # Step 4: Verify the response status is 404
    assert update_response.status_code == 404, f"Expected status 404, got {update_response.status_code}: {update_response.text}"
    
    # Step 5: Verify the response body contains 'detail' with exact text
    response_body = update_response.json()
    assert "detail" in response_body, f"Response body does not contain 'detail' field: {response_body}"
    assert response_body["detail"] == "The user with this id does not exist in the system", \
        f"Expected detail 'The user with this id does not exist in the system', got '{response_body['detail']}'"
