import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_delete_nonexistent_user_returns_404():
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

    # Step 2: Generate a random UUID for a non-existent user
    random_user_id = str(uuid.uuid4())
    
    # Step 3: Attempt to delete the user with the random UUID
    delete_url = f"{BASE_URL}/api/v1/users/{random_user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    delete_response = requests.delete(delete_url, headers=headers)

    # Step 4: Verify the response status is 404
    assert delete_response.status_code == 404, f"Expected status 404, got {delete_response.status_code}"

    # Step 5: Verify the response JSON body contains a 'detail' field equal to 'User not found'
    response_json = delete_response.json()
    assert "detail" in response_json, "Response JSON does not contain 'detail' field"
    assert response_json["detail"] == "User not found", f"Expected detail 'User not found', got '{response_json['detail']}'"
