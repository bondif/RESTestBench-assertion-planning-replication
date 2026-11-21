import time
import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"
MAILCATCHER_URL = "http://localhost:1080"


def _get_admin_token() -> str:
    """Get an admin access token using default superuser credentials."""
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


def _create_test_user(token: str) -> str:
    """Create a new test user and return their email."""
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "email": email,
            "password": "testpass123",
            "full_name": "Test User",
        },
    )
    assert resp.status_code == 200, f"Failed to create test user: {resp.text}"
    return email


def _wait_for_mailcatcher_email(email: str, timeout: int = 10) -> dict:
    """Wait for an email to appear in Mailcatcher and return it."""
    start = time.time()
    while time.time() - start < timeout:
        resp = requests.get(f"{MAILCATCHER_URL}/messages")
        if resp.status_code == 200:
            messages = resp.json()
            for msg in messages:
                to_field = msg.get("to", "")
                if email in to_field:
                    return msg
        time.sleep(0.5)
    raise AssertionError(f"Email to {email} not found in Mailcatcher within {timeout}s")


def test_password_recovery_sends_email():
    # Get admin token
    token = _get_admin_token()

    # Create a test user
    email = _create_test_user(token)

    # Request password recovery
    resp = requests.post(f"{BASE_URL}/api/v1/password-recovery/{email}")

    # Assert 200 status
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"

    # Assert response body contains 'message' field
    body = resp.json()
    assert "message" in body, f"Response body missing 'message' field: {body}"

    # Wait for email in Mailcatcher
    mail = _wait_for_mailcatcher_email(email)

    # Assert email is retrievable via Mailcatcher (implicitly done by _wait_for_mailcatcher_email)
    # Assert 'to' field matches the email address
    to_field = mail.get("to", "")
    assert email in to_field, f"Email 'to' field '{to_field}' does not contain '{email}'"
