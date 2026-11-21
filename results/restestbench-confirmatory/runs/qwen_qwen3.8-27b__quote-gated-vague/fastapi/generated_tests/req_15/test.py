import time
import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"
MAILCATCHER_URL = "http://localhost:1080"


def _get_admin_token() -> str:
    """Get an admin access token using the default superuser credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "admin12345",
            "grant_type": "password",
        },
    )
    assert resp.status_code == 200, f"Failed to get admin token: {resp.text}"
    return resp.json()["access_token"]


def _create_test_user(admin_token: str) -> dict:
    """Create a new test user and return the user public data."""
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "email": email,
            "password": "testpass123",
            "full_name": "Test User",
        },
    )
    assert resp.status_code == 200, f"Failed to create test user: {resp.text}"
    return resp.json()


def _get_mailcatcher_messages() -> list:
    """Fetch all messages from MailCatcher."""
    resp = requests.get(f"{MAILCATCHER_URL}/messages")
    assert resp.status_code == 200, f"Failed to fetch MailCatcher messages: {resp.text}"
    return resp.json()


def _wait_for_email(email: str, timeout: int = 10) -> dict:
    """Wait for an email to appear in MailCatcher for the given recipient."""
    start_time = time.time()
    while time.time() - start_time < timeout:
        messages = _get_mailcatcher_messages()
        for msg in messages:
            # Check if the message is addressed to our email
            to_field = msg.get("to", "")
            if email in to_field:
                return msg
        time.sleep(0.5)
    raise AssertionError(f"No email found for {email} in MailCatcher within {timeout}s")


def test_password_recovery_sends_email_to_correct_recipient():
    # Step 1: Get admin token
    admin_token = _get_admin_token()

    # Step 2: Create a test user
    user = _create_test_user(admin_token)
    user_email = user["email"]

    # Step 3: Request password recovery
    resp = requests.post(f"{BASE_URL}/api/v1/password-recovery/{user_email}")
    assert resp.status_code == 200, f"Password recovery request failed: {resp.text}"
    body = resp.json()
    assert "message" in body, "Response should contain a 'message' field"

    # Step 4: Verify email was sent to the correct recipient via MailCatcher
    msg = _wait_for_email(user_email, timeout=15)
    assert user_email in msg.get("to", ""), f"Email not sent to correct recipient. Expected {user_email}, got {msg.get('to')}"
