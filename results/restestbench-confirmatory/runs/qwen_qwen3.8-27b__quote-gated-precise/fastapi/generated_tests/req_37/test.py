import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_update_nonexistent_user_returns_404():
    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 2: Generate a new UUID for a non-existent user
    non_existent_user_id = str(uuid.uuid4())
    
    # Step 3: Attempt to update the non-existent user
    update_url = f"{BASE_URL}/api/v1/users/{non_existent_user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    update_payload = {
        "full_name": "Updated_full_name"
    }
    
    update_response = requests.patch(update_url, headers=headers, json=update_payload)
    
    # Step 4: Verify the response status is 404
    assert update_response.status_code == 404, f"Expected status 404, but got {update_response.status_code}"
    
    # Step 5: Verify the response body contains the expected detail message
    response_body = update_response.json()
    assert "detail" in response_body, "Response body does not contain 'detail' field"
    assert response_body["detail"] == "The user with this id does not exist in the system", \
        f"Expected detail message 'The user with this id does not exist in the system', but got '{response_body['detail']}'"
