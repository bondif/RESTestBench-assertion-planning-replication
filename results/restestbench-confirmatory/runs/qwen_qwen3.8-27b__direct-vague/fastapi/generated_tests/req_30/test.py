import pytest
import requests

BASE_URL = "http://localhost:8000"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"
NEW_PASSWORD = "newpassword456"
ORIGINAL_PASSWORD = "password123"


def test_superuser_can_change_own_password_and_change_it_back():
    """
    Verify the superuser (admin@example.com / password123) can change their own password and change it back.
    """
    # Step 1: Login with original credentials to get access token
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        }
    )
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, f"Access token not found in response: {token_data}"
    access_token = token_data["access_token"]
    assert access_token, "Access token should not be empty"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    # Step 2: Change password to new password
    change_password_response = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        headers=headers,
        json={
            "current_password": ADMIN_PASSWORD,
            "new_password": NEW_PASSWORD
        }
    )
    assert change_password_response.status_code == 200, f"Password change failed with status {change_password_response.status_code}: {change_password_response.text}"
    
    change_password_data = change_password_response.json()
    assert "message" in change_password_data, f"Message not found in response: {change_password_data}"
    
    # Step 3: Verify old password no longer works
    old_password_login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        }
    )
    assert old_password_login_response.status_code != 200, "Old password should not work after change"
    
    # Step 4: Verify new password works
    new_password_login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": ADMIN_EMAIL,
            "password": NEW_PASSWORD
        }
    )
    assert new_password_login_response.status_code == 200, f"New password login failed with status {new_password_login_response.status_code}: {new_password_login_response.text}"
    
    new_token_data = new_password_login_response.json()
    assert "access_token" in new_token_data, f"Access token not found in response: {new_token_data}"
    new_access_token = new_token_data["access_token"]
    assert new_access_token, "Access token should not be empty"
    
    new_headers = {
        "Authorization": f"Bearer {new_access_token}"
    }
    
    # Step 5: Change password back to original
    change_back_response = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        headers=new_headers,
        json={
            "current_password": NEW_PASSWORD,
            "new_password": ORIGINAL_PASSWORD
        }
    )
    assert change_back_response.status_code == 200, f"Password change back failed with status {change_back_response.status_code}: {change_back_response.text}"
    
    change_back_data = change_back_response.json()
    assert "message" in change_back_data, f"Message not found in response: {change_back_data}"
    
    # Step 6: Verify original password works again
    original_password_login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": ADMIN_EMAIL,
            "password": ORIGINAL_PASSWORD
        }
    )
    assert original_password_login_response.status_code == 200, f"Original password login failed with status {original_password_login_response.status_code}: {original_password_login_response.text}"
    
    original_token_data = original_password_login_response.json()
    assert "access_token" in original_token_data, f"Access token not found in response: {original_token_data}"
    original_access_token = original_token_data["access_token"]
    assert original_access_token, "Access token should not be empty"
    
    # Step 7: Verify new password no longer works
    new_password_login_response_2 = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": ADMIN_EMAIL,
            "password": NEW_PASSWORD
        }
    )
    assert new_password_login_response_2.status_code != 200, "New password should not work after changing back"
