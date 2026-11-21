import time

import pytest
import requests


@pytest.mark.parametrize(
    "email,password,full_name",
    [("test15@example.com", "StrongPass123!", "Test User")],
)
def test_password_recovery_email_sent(email: str, password: str, full_name: str):
    api_base = "http://localhost:8000"
    mailcatcher_base = "http://localhost:1080"

    # ------------------------------------------------------------------
    # 1. Register a new user (signup)
    # ------------------------------------------------------------------
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    signup_resp = requests.post(f"{api_base}/api/v1/users/signup", json=signup_payload)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    # Expected response schema: UserPublic
    assert isinstance(signup_data, dict)
    assert signup_data.get("email") == email
    assert "id" in signup_data and isinstance(signup_data["id"], str)

    # ------------------------------------------------------------------
    # 2. Trigger password recovery
    # ------------------------------------------------------------------
    recover_resp = requests.post(f"{api_base}/api/v1/password-recovery/{email}")
    assert recover_resp.status_code == 200, f"Recovery endpoint error: {recover_resp.text}"
    recover_json = recover_resp.json()
    # Expected response schema: Message with exact text
    assert isinstance(recover_json, dict)
    assert recover_json.get("message") == "Password recovery email sent"

    # ------------------------------------------------------------------
    # 3. Verify that an email was sent via MailCatcher
    # ------------------------------------------------------------------
    # MailCatcher may need a moment to receive the message; retry a few times.
    max_tries = 5
    found = False
    for attempt in range(max_tries):
        msgs_resp = requests.get(f"{mailcatcher_base}/messages")
        assert msgs_resp.status_code == 200, f"MailCatcher error: {msgs_resp.text}"
        messages = msgs_resp.json()
        assert isinstance(messages, list)

        for msg in messages:
            # MailCatcher message format includes a "recipients" list.
            recipients = msg.get("recipients", [])
            if email in recipients:
                found = True
                break
        if found:
            break
        time.sleep(1)  # wait a bit before next poll

    assert found, f"No email sent to {email} was found in MailCatcher messages"
