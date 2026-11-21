import uuid
import time

import requests
import pytest

BASE_URL = "http://localhost:8000"
MAILCATCHER_URL = "http://localhost:1080"


def _unique_email() -> str:
    """Generate a unique email address for testing."""
    return f"test-{uuid.uuid4().hex}@example.com"


def test_password_recovery_email_sent():
    """
    1. Register a new user via POST /api/v1/users/signup.
       - Expect a 200 response.
       - Response JSON must contain the same email that was sent.
    2. Request password recovery for that email via POST /api/v1/password-recovery/{email}.
       - Expect a 200 response.
    3. Verify that mailcatcher (http://localhost:1080) received an email addressed to the user.
    """
    email = _unique_email()
    password = "StrongPass123!"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }

    # ------------------------------------------------------------------
    # 1. Sign‑up the user
    # ------------------------------------------------------------------
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=10,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert signup_data.get("email") == email, "Returned email does not match the one used for signup"

    # ------------------------------------------------------------------
    # 2. Request password recovery
    # ------------------------------------------------------------------
    recovery_resp = requests.post(
        f"{BASE_URL}/api/v1/password-recovery/{email}",
        timeout=10,
    )
    assert recovery_resp.status_code == 200, f"Password recovery request failed: {recovery_resp.text}"

    # Give the mailer a moment to deliver the message
    time.sleep(1)

    # ------------------------------------------------------------------
    # 3. Check mailcatcher for the sent email
    # ------------------------------------------------------------------
    # Mailcatcher exposes a JSON endpoint at /messages (or /messages.json).
    # We'll try both; the first successful one will be used.
    messages_endpoint = f"{MAILCATCHER_URL}/messages"
    try:
        mail_resp = requests.get(messages_endpoint, timeout=10)
        mail_resp.raise_for_status()
        messages = mail_resp.json()
    except Exception:
        # Fallback to the .json variant
        mail_resp = requests.get(f"{messages_endpoint}.json", timeout=10)
        mail_resp.raise_for_status()
        messages = mail_resp.json()

    # The structure of each message varies by mailcatcher version.
    # We look for a field that contains the list of recipients.
    # Common fields are "recipients" or "to".
    found = False
    for msg in messages:
        recipients = msg.get("recipients") or msg.get("to")
        if isinstance(recipients, list) and email in recipients:
            found = True
            break
        # Some versions store a single string
        if isinstance(recipients, str) and email == recipients:
            found = True
            break

    assert found, f"No email sent to {email} was found in mailcatcher messages"
