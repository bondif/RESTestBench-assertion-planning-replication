import re
import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_password_reset_flow():
    # Step 1: Authenticate as superuser
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
            "grant_type": "password",
        },
    )
    assert login_resp.status_code == 200
    access_token = login_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Create a new user with a generated email and initial password
    generated_email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    initial_password = "initialpass123"
    create_user_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers=auth_headers,
        json={
            "email": generated_email,
            "password": initial_password,
            "full_name": "Test User",
        },
    )
    assert create_user_resp.status_code == 200

    # Step 3: Request the password-recovery HTML content for the created user's email
    recovery_resp = requests.post(
        f"{BASE_URL}/api/v1/password-recovery-html-content/{generated_email}",
        headers=auth_headers,
    )
    assert recovery_resp.status_code == 200
    html_content = recovery_resp.text

    # Step 4: Extract the reset token from the HTML content
    # The token is typically embedded in a URL like /reset-password/?token=<token>
    token_match = re.search(r"token=([a-zA-Z0-9\-_]+)", html_content)
    assert token_match is not None, "Reset token not found in HTML content"
    reset_token = token_match.group(1)

    # Step 5: Submit the password reset request using the extracted reset token and a new password
    new_password = "newpassword123"
    reset_resp = requests.post(
        f"{BASE_URL}/api/v1/reset-password/",
        json={
            "token": reset_token,
            "new_password": new_password,
        },
    )

    # Assertions based on planned_assertions
    assert reset_resp.status_code == 200
    assert reset_resp.json() == {"message": "Password updated successfully"}

    # Step 6: Verify that login with the new password succeeds (returns 200)
    new_login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": generated_email,
            "password": new_password,
            "grant_type": "password",
        },
    )
    assert new_login_resp.status_code == 200
