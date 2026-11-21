import requests

BASE_URL = "http://localhost:8000"
MAILCATCHER_URL = "http://localhost:1080"


def test_user_signup_and_password_recovery():
    # 1. Register a new user
    signup_payload = {
        "email": "test15@example.com",
        "password": "Password123",  # meets the 8‑40 character requirement
        # "full_name" is optional
    }
    signup_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=10,
    )
    # No explicit assertions per the empty `planned_assertions` list

    # 2. Trigger password recovery for the newly created user
    recovery_response = requests.post(
        f"{BASE_URL}/api/v1/password-recovery/{signup_payload['email']}",
        timeout=10,
    )
    # No explicit assertions per the empty `planned_assertions` list

    # 3. Verify that an email was captured by MailCatcher
    # (MailCatcher runs on port 1080 and exposes /messages)
    messages_response = requests.get(
        f"{MAILCATCHER_URL}/messages",
        timeout=10,
    )
    # No explicit assertions; the request is made to ensure the endpoint is reachable
