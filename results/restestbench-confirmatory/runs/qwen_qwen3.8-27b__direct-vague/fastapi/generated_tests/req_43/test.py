import pytest
import requests


def test_superuser_cannot_delete_own_account():
    """
    Verify a superuser (username 'admin@example.com' and password 'password123')
    cannot delete their own account by their own id.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Login as superuser to get access token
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
    
    # Step 2: Get current user info to obtain the superuser's ID
    me_url = f"{base_url}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    me_response = requests.get(me_url, headers=headers)
    assert me_response.status_code == 200, f"Failed to get current user info with status {me_response.status_code}: {me_response.text}"
    
    user_data = me_response.json()
    assert "id" in user_data, "User ID not found in response"
    assert "email" in user_data, "User email not found in response"
    assert user_data["email"] == "admin@example.com", f"Expected email 'admin@example.com', got '{user_data['email']}'"
    assert user_data.get("is_superuser", False) is True, "User is not a superuser"
    
    user_id = user_data["id"]
    
    # Step 3: Attempt to delete the superuser's own account using their own ID
    delete_url = f"{base_url}/api/v1/users/{user_id}"
    
    delete_response = requests.delete(delete_url, headers=headers)
    
    # The requirement states that a superuser CANNOT delete their own account.
    # Therefore, the API should return an error (e.g., 400, 403, 409, etc.)
    # and NOT return 200 (success).
    assert delete_response.status_code != 200, \
        f"Superuser was able to delete their own account (status {delete_response.status_code}). " \
        f"Expected a non-200 status code to indicate the operation was blocked."
    
    # Additionally, verify that the user still exists after the failed deletion attempt
    verify_response = requests.get(me_url, headers=headers)
    assert verify_response.status_code == 200, \
        f"User account was deleted despite the deletion attempt being blocked. " \
        f"GET /users/me returned status {verify_response.status_code}: {verify_response.text}"
    
    verify_data = verify_response.json()
    assert verify_data["id"] == user_id, "User ID changed after deletion attempt"
    assert verify_data["email"] == "admin@example.com", "User email changed after deletion attempt"
