import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_superuser_cannot_delete_own_account():
    # Login as superuser
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200, "Failed to login as superuser"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # Get current user info to confirm we are a superuser and get our ID
    me_response = requests.get(f"{BASE_URL}/api/v1/users/me", headers=headers)
    assert me_response.status_code == 200, "Failed to get current user info"
    
    user_data = me_response.json()
    assert user_data.get("is_superuser") is True, "Logged in user is not a superuser"
    user_id = user_data["id"]
    
    # Attempt to delete own account
    delete_response = requests.delete(f"{BASE_URL}/api/v1/users/me", headers=headers)
    
    # A superuser should be prevented from deleting their own account
    # Typically this results in a 400 Bad Request or 403 Forbidden
    assert delete_response.status_code in [400, 403], \
        f"Superuser was able to delete their own account. Status code: {delete_response.status_code}"
