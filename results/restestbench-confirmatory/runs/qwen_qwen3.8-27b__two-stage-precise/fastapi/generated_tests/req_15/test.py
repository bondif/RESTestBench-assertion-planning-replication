import requests
import time

BASE_URL = "http://localhost:8000"
MAILCATCHER_URL = "http://localhost:1080"


def test_password_recovery_flow():
    email = "test15@example.com"
    password = "testpass123"
    full_name = "Test User 15"

    # Step 1: Register a normal user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    assert signup_response.status_code == 200, f"Signup failed with status {signup_response.status_code}: {signup_response.text}"

    # Step 2: Request password recovery email
    recovery_url = f"{BASE_URL}/api/v1/password-recovery/{email}"
    recovery_response = requests.post(recovery_url)
    assert recovery_response.status_code == 200, f"Password recovery request failed with status {recovery_response.status_code}: {recovery_response.text}"
    
    # Step 3: Verify response message
    recovery_data = recovery_response.json()
    assert "message" in recovery_data, f"Response does not contain 'message' field: {recovery_data}"
    assert recovery_data["message"] == "Password recovery email sent", f"Unexpected message: {recovery_data['message']}"

    # Step 4: Verify email was sent via Mailcatcher
    # Allow a short delay for email delivery
    time.sleep(1)
    
    mailcatcher_messages_url = f"{MAILCATCHER_URL}/messages"
    mailcatcher_response = requests.get(mailcatcher_messages_url)
    assert mailcatcher_response.status_code == 200, f"Mailcatcher request failed with status {mailcatcher_response.status_code}"
    
    messages = mailcatcher_response.json()
    # Check if any message was sent to the correct recipient
    found_email = False
    for message in messages:
        recipients = message.get("to", [])
        # Recipients can be a list of strings or list of objects with 'address'
        for recipient in recipients:
            if isinstance(recipient, str):
                if recipient == email:
                    found_email = True
                    break
            elif isinstance(recipient, dict):
                if recipient.get("address") == email:
                    found_email = True
                    break
        if found_email:
            break
    
    assert found_email, f"No email found for {email} in Mailcatcher messages: {messages}"
