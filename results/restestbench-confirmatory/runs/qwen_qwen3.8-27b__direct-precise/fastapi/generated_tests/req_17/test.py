import pytest
import requests
import uuid
import re
import time

BASE_URL = "http://localhost:8000"


def test_password_recovery_flow():
    # Step 1: Authenticate as superuser
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200, f"Superuser login failed: {login_response.text}"
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Create a new user with a generated email and initial password
    unique_id = str(uuid.uuid4())
    new_user_email = f"testuser_{unique_id}@example.com"
    initial_password = "initialpass123"
    
    create_user_data = {
        "email": new_user_email,
        "password": initial_password,
        "full_name": "Test User"
    }
    create_user_response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=create_user_data,
        headers=headers
    )
    assert create_user_response.status_code == 200, f"User creation failed: {create_user_response.text}"
    user_data = create_user_response.json()
    assert user_data["email"] == new_user_email, "Created user email does not match"
    assert "id" in user_data, "User ID not found in response"

    # Step 3: Request the password-recovery HTML content for the created user's email
    recovery_html_response = requests.post(
        f"{BASE_URL}/api/v1/password-recovery-html-content/{new_user_email}",
        headers=headers
    )
    assert recovery_html_response.status_code == 200, f"Password recovery HTML request failed: {recovery_html_response.text}"
    html_content = recovery_html_response.text
    
    # Extract the reset token from the HTML content
    # The token is typically in a URL like /reset-password/?token=...
    token_match = re.search(r'token=([a-zA-Z0-9\-_]+)', html_content)
    assert token_match is not None, f"Reset token not found in HTML content: {html_content[:500]}"
    reset_token = token_match.group(1)
    assert len(reset_token) > 0, "Reset token is empty"

    # Step 4: Submit the password reset request using the extracted reset token and a new password
    new_password = "newpassword456"
    reset_data = {
        "token": reset_token,
        "new_password": new_password
    }
    reset_response = requests.post(
        f"{BASE_URL}/api/v1/reset-password/",
        json=reset_data
    )
    assert reset_response.status_code == 200, f"Password reset failed: {reset_response.text}"
    reset_json = reset_response.json()
    assert reset_json == {"message": "Password updated successfully"}, f"Unexpected reset response: {reset_json}"

    # Step 5: Verify that login with the new password succeeds
    new_login_data = {
        "grant_type": "password",
        "username": new_user_email,
        "password": new_password
    }
    new_login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=new_login_data
    )
    assert new_login_response.status_code == 200, f"Login with new password failed: {new_login_response.text}"
    new_token_data = new_login_response.json()
    assert "access_token" in new_token_data, "Access token not found in new login response"
