import pytest
import requests


def test_superuser_cannot_delete_own_account():
    """
    Verify that a superuser cannot delete their own account.
    
    Steps:
    1. Log in as a superuser to get an access token.
    2. Attempt to delete the superuser's own account using DELETE /api/v1/users/me.
    3. Assert that the request fails (non-200 status code).
    4. Verify that the superuser account still exists by fetching /api/v1/users/me.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Log in as superuser
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Set up auth header
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    # Step 2: Attempt to delete own account
    delete_url = f"{base_url}/api/v1/users/me"
    delete_response = requests.delete(delete_url, headers=headers)
    
    # The deletion should fail - superuser cannot delete their own account
    # Expected: 400 Bad Request or 403 Forbidden or similar error
    assert delete_response.status_code != 200, \
        f"Superuser was able to delete their own account (status {delete_response.status_code})"
    
    # Step 3: Verify the account still exists
    me_url = f"{base_url}/api/v1/users/me"
    me_response = requests.get(me_url, headers=headers)
    
    assert me_response.status_code == 200, \
        f"Failed to fetch user after deletion attempt, status {me_response.status_code}: {me_response.text}"
    
    user_data = me_response.json()
    assert "id" in user_data, "User ID not found in response"
    assert "email" in user_data, "User email not found in response"
    assert user_data["email"] == "admin@example.com", \
        f"Expected email 'admin@example.com', got '{user_data['email']}'"
    assert user_data.get("is_superuser", False) is True, \
        "User should still be a superuser"
