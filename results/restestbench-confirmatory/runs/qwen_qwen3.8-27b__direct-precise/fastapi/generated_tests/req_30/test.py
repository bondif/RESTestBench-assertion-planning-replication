import requests
import pytest
import uuid
import string
import random

BASE_URL = "http://localhost:8000"
SUPERUSER_EMAIL = "admin@example.com"
ORIGINAL_PASSWORD = "password123"


def generate_password(length=12):
    """Generate a random password with letters and digits."""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


def login(email, password):
    """Login and return the access token."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "username": email,
        "password": password
    }
    response = requests.post(url, data=data)
    return response


def test_superuser_password_update_and_revert():
    """
    Test that a superuser can update their own password and then revert it back.
    
    Steps:
    1. Login with superuser credentials to get access token
    2. Update the superuser's password using the current password and a new password
    3. Verify response status is 200 and message is 'Password updated successfully'
    4. Verify login with the NEW password succeeds
    5. Revert the password back to the original
    6. Verify response status is 200
    7. Verify login with the ORIGINAL password succeeds again
    """
    # Step 1: Login with superuser credentials
    login_response = login(SUPERUSER_EMAIL, ORIGINAL_PASSWORD)
    assert login_response.status_code == 200, f"Initial login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Response does not contain access_token"
    access_token = token_data["access_token"]
    assert access_token, "Access token is empty"
    
    # Generate a new password
    new_password = generate_password()
    
    # Step 2: Update the superuser's password
    update_url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    update_payload = {
        "current_password": ORIGINAL_PASSWORD,
        "new_password": new_password
    }
    
    update_response = requests.patch(update_url, headers=headers, json=update_payload)
    
    # Step 3: Verify response status is 200 and message
    assert update_response.status_code == 200, f"Password update failed with status {update_response.status_code}: {update_response.text}"
    
    update_data = update_response.json()
    assert "message" in update_data, "Response does not contain 'message' field"
    assert update_data["message"] == "Password updated successfully", f"Expected message 'Password updated successfully', got '{update_data['message']}'"
    
    # Step 4: Verify login with the NEW password succeeds
    new_login_response = login(SUPERUSER_EMAIL, new_password)
    assert new_login_response.status_code == 200, f"Login with new password failed with status {new_login_response.status_code}: {new_login_response.text}"
    
    new_token_data = new_login_response.json()
    assert "access_token" in new_token_data, "Response does not contain access_token after new password login"
    new_access_token = new_token_data["access_token"]
    assert new_access_token, "Access token is empty after new password login"
    
    # Step 5: Revert the password back to the original
    revert_headers = {
        "Authorization": f"Bearer {new_access_token}",
        "Content-Type": "application/json"
    }
    revert_payload = {
        "current_password": new_password,
        "new_password": ORIGINAL_PASSWORD
    }
    
    revert_response = requests.patch(update_url, headers=revert_headers, json=revert_payload)
    
    # Step 6: Verify response status is 200
    assert revert_response.status_code == 200, f"Password revert failed with status {revert_response.status_code}: {revert_response.text}"
    
    revert_data = revert_response.json()
    assert "message" in revert_data, "Response does not contain 'message' field after revert"
    assert revert_data["message"] == "Password updated successfully", f"Expected message 'Password updated successfully' after revert, got '{revert_data['message']}'"
    
    # Step 7: Verify login with the ORIGINAL password succeeds again
    original_login_response = login(SUPERUSER_EMAIL, ORIGINAL_PASSWORD)
    assert original_login_response.status_code == 200, f"Login with original password after revert failed with status {original_login_response.status_code}: {original_login_response.text}"
    
    original_token_data = original_login_response.json()
    assert "access_token" in original_token_data, "Response does not contain access_token after original password login"
    original_access_token = original_token_data["access_token"]
    assert original_access_token, "Access token is empty after original password login"
