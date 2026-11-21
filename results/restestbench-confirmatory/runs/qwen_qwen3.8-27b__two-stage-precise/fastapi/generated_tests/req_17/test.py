import re
import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_password_recovery_flow():
    # Step 1: Authenticate as superuser
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
            "grant_type": "password",
        },
    )
    assert login_resp.status_code == 200, f"Superuser login failed: {login_resp.status_code} {login_resp.text}"
    token_data = login_resp.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Create a new user with a generated email and initial password
    generated_email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    initial_password = "initialpass123"
    create_user_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers=headers,
        json={
            "email": generated_email,
            "password": initial_password,
            "full_name": "Test User",
        },
    )
    assert create_user_resp.status_code == 200, f"User creation failed: {create_user_resp.status_code} {create_user_resp.text}"

    # Step 3: Request password-recovery HTML content for the created user's email
    recovery_resp = requests.post(
        f"{BASE_URL}/api/v1/password-recovery-html-content/{generated_email}",
        headers=headers,
    )
    assert recovery_resp.status_code == 200, f"Password recovery HTML request failed: {recovery_resp.status_code} {recovery_resp.text}"
    html_content = recovery_resp.text

    # Step 4: Extract the reset token from the HTML content
    # The token is typically embedded in a URL like /reset-password/?token=<token>
    match = re.search(r"token=([a-zA-Z0-9\-_]+)", html_content)
    assert match is not None, f"Could not extract reset token from HTML content: {html_content[:500]}"
    reset_token = match.group(1)

    # Step 5: Submit the password reset request
    new_password = "newpassword456"
    reset_resp = requests.post(
        f"{BASE_URL}/api/v1/reset-password/",
        json={
            "token": reset_token,
            "new_password": new_password,
        },
    )

    # Step 6: Verify the password reset response
    assert reset_resp.status_code == 200, f"Password reset failed: {reset_resp.status_code} {reset_resp.text}"
    assert reset_resp.json() == {"message": "Password updated successfully"}, f"Unexpected response: {reset_resp.json()}"

    # Step 7: Verify that login with the new password succeeds
    new_login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": generated_email,
            "password": new_password,
            "grant_type": "password",
        },
    )
    assert new_login_resp.status_code == 200, f"Login with new password failed: {new_login_resp.status_code} {new_login_resp.text}"
