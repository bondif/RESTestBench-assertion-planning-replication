import pytest
import requests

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
    
    # Get current user info to obtain user ID
    me_response = requests.get(f"{BASE_URL}/api/v1/users/me", headers=headers)
    assert me_response.status_code == 200, "Failed to get current user info"
    
    user_data = me_response.json()
    user_id = user_data["id"]
    
    # Verify the user is a superuser
    assert user_data.get("is_superuser", False) is True, "Test user is not a superuser"
    
    # Attempt to delete own account via DELETE /api/v1/users/me
    delete_me_response = requests.delete(f"{BASE_URL}/api/v1/users/me", headers=headers)
    assert delete_me_response.status_code != 200, "Superuser was able to delete their own account via /users/me"
    
    # Attempt to delete own account via DELETE /api/v1/users/{user_id}
    delete_by_id_response = requests.delete(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)
    assert delete_by_id_response.status_code != 200, "Superuser was able to delete their own account via /users/{user_id}"
