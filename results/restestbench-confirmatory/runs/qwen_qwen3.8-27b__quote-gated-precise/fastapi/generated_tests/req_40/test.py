import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_superuser_cannot_delete_own_account():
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

    # Step 2: Attempt to delete the authenticated user's own account
    delete_url = f"{BASE_URL}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    delete_response = requests.delete(delete_url, headers=headers)

    # Step 3: Verify the response status is 403
    assert delete_response.status_code == 403, f"Expected status 403, got {delete_response.status_code}"

    # Step 4: Verify the response body JSON has a 'detail' field equal to the expected message
    response_body = delete_response.json()
    assert "detail" in response_body, "Response body does not contain 'detail' field"
    assert response_body["detail"] == "Super users are not allowed to delete themselves", \
        f"Expected detail 'Super users are not allowed to delete themselves', got '{response_body['detail']}'"
