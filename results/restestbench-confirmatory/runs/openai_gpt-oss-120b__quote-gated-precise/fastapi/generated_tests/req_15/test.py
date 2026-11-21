import requests

API_BASE = "http://localhost:8000"
MAILCATCHER_BASE = "http://localhost:1080"

def test_user_signup_and_password_recovery():
    # 1. Register a new user
    signup_url = f"{API_BASE}/api/v1/users/signup"
    signup_payload = {
        "email": "test15@example.com",
        "password": "Password123",
        "full_name": "Test User"
    }
    signup_resp = requests.post(signup_url, json=signup_payload)
    # No explicit assertions – the test will fail if the request raises an exception
    # or returns a non‑2xx status that triggers an HTTPError when .raise_for_status() is called.
    signup_resp.raise_for_status()

    # 2. Trigger password recovery for the newly created user
    recovery_url = f"{API_BASE}/api/v1/password-recovery/{signup_payload['email']}"
    recovery_resp = requests.post(recovery_url)
    recovery_resp.raise_for_status()

    # 3. Verify that an email was sent via MailCatcher
    messages_url = f"{MAILCATCHER_BASE}/messages"
    messages_resp = requests.get(messages_url)
    messages_resp.raise_for_status()
    # The response body contains a JSON list of messages; we simply retrieve it.
    _messages = messages_resp.json()
    # No further assertions are made, as the planned_assertions list is empty.
