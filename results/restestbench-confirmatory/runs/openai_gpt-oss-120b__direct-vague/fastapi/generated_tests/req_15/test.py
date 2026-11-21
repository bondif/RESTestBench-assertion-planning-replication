```python
import uuid
import time

import pytest
import requests

API_BASE = "http://localhost:8000"
MAILCATCHER_BASE = "http://localhost:1080"


def _clear_mailcatcher():
    """Remove all messages from mailcatcher to avoid cross‑test contamination."""
    resp = requests.delete(f"{MAILCATCHER_BASE}/messages")
    assert resp.status_code in (200, 204), f"Failed to clear mailcatcher: {resp.status_code}"


def _register_user(email: str, password: str, full_name: str) -> dict:
    payload = {"email": email, "password": password, "full_name": full_name}
    resp = requests.post(f"{API_BASE}/api/v1/users/signup", json=payload)
    assert resp.status_code == 200, f"User registration failed: {resp.text}"
    data = resp.json()
    # Verify the response contains the expected fields and values
    assert isinstance(data, dict)
    assert data.get("email") == email
    assert "id" in data
    return data


def _request_password_recovery(email: str) -> dict:
    resp = requests.post(f"{API_BASE}/api/v1/password-recovery/{email}")
    assert resp.status_code == 200, f"Password recovery request failed: {resp.text}"
    data = resp.json()
    assert isinstance(data, dict)
    assert "message" in data
    return data


def _fetch_mailcatcher_messages() -> list:
    resp = requests.get(f"{MAILCATCHER_BASE}/messages")
    assert resp.status_code == 200, f"Fetching messages failed: {resp.text}"
    return resp.json()


def test_password_recovery_sends_email():
    # ----------------------------------------------------------------------
    # Arrange – create a fresh user and ensure mailcatcher is empty
    # ----------------------------------------------------------------------
    _clear_mailcatcher()
    unique_id = uuid.uuid4().hex
    test_email = f"testuser_{unique_id}@example.com"
    test_password = "StrongPass123!"
    test_full_name = "Test User"

    _register_user(email=test_email, password=test_password, full_name=test_full_name)

    # ----------------------------------------------------------------------
    # Act – trigger password recovery
    # ----------------------------------------------------------------------
    _request_password_recovery(email=test_email)

    # ----------------------------------------------------------------------
    # Assert – an email was sent to the correct recipient with expected content
    # ----------------------------------------------------------------------
    # Mail may take a moment to appear; poll for up to 5 seconds.
    email_message = None
    for _ in range(10):
        messages = _fetch_mailcatcher_messages()
        # Mailcatcher messages can expose recipients via "recipients" (list) or "to" (list)
        for msg in messages:
            recipients = msg.get("recipients") or msg.get("to") or []
            if isinstance
