import time
import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"
MAILCATCHER_URL = "http://localhost:1080"


def _create_user(email: str, password: str) -> dict:
    """Create a new user via the public signup endpoint."""
    payload = {
        "email": email,
        "password": password,
        # full_name is optional
    }
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload)
    resp.raise_for_status()
    return resp.json()


def _request_password_recovery(email: str) -> requests.Response:
    """Trigger password recovery for the given email."""
    return requests.post(f"{BASE_URL}/api/v1/password-recovery/{email}")


def _fetch_mailcatcher_messages() -> list:
    """Retrieve the list of captured emails from mailcatcher."""
    resp = requests.get(f"{MAILCATCHER_URL}/messages")
    resp.raise_for_status()
    return resp.json()


@pytest.mark.parametrize(
    "email,password",
    [
        (f"test_user_{uuid.uuid4().hex[:8]}@example.com", "StrongPass123!")
    ],
)
def test_password_recovery_sends_email(email: str, password: str):
    """
    Ensure requesting password recovery works and an email is actually sent
    to the correct recipient (verify via mailcatcher at localhost:1080).
    """

    # 1. Create a user that we can recover the password for.
    _create_user(email, password)

    # 2. Request password recovery.
    recovery_resp = _request_password_recovery(email)

    # Assertion: requesting password recovery works (i.e., returns 200)
    assert recovery_resp.status_code == 200, "Password recovery endpoint did not return 200"

    # 3. Give the system a moment to deliver the email to mailcatcher.
    time.sleep(1)

    # 4. Verify that an email was sent to the correct recipient.
    messages = _fetch_mailcatcher_messages()
    # Assertion: an email is actually sent to the correct recipient
    assert any(
        email in msg.get("recipients", [])
        for msg in messages
    ), f"No email found in mailcatcher for recipient {email}"
