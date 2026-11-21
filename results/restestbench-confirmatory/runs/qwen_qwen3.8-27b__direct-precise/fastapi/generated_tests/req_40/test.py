import pytest
import requests


def test_superuser_cannot_delete_own_account():
    """
    Test that a superuser cannot delete their own account.
    
    Steps:
    1. Authenticate as superuser (admin@example.com / password123)
    2. Attempt to delete the authenticated user's own account
    3. Verify response status is 403
    4. Verify response body has 'detail' field equal to 'Super users are not allowed to delete themselves'
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Authenticate as superuser
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response missing 'access_token'"
    access_token = token_data["access_token"]
    
    # Step 2: Attempt to delete the authenticated user's own account
    delete_url = f"{base_url}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    delete_response = requests.delete(delete_url, headers=headers)
    
    # Step 3: Verify response status is 403
    assert delete_response.status_code == 403, f"Expected status 403, got {delete_response.status_code}: {delete_response.text}"
    
    # Step 4: Verify response body has 'detail' field equal to 'Super users are not allowed to delete themselves'
    response_body = delete_response.json()
    assert "detail" in response_body, f"Response body missing 'detail' field: {response_body}"
    assert response_body["detail"] == "Super users are not allowed to delete themselves", \
        f"Expected detail 'Super users are not allowed to delete themselves', got '{response_body['detail']}'"
