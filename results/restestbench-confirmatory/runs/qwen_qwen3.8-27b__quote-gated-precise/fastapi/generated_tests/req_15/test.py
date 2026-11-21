import requests
import time
import pytest

BASE_URL = "http://localhost:8000"
MAILCATCHER_URL = "http://localhost:1080"
EMAIL = "test15@example.com"
PASSWORD = "testpass123"
FULL_NAME = "Test User 15"


def test_password_recovery_email_sent():
    # Step 1: Register a normal user
    signup_payload = {
        "email": EMAIL,
        "password": PASSWORD,
        "full_name": FULL_NAME
    }
    signup_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload
    )
    # We don't assert on signup response status per planned_assertions, 
    # but we need the user to exist for the recovery to work.
    # If signup fails, the test will likely fail at the recovery step or mailcatcher check.
    
    # Step 2: Request password recovery
    recovery_response = requests.post(
        f"{BASE_URL}/api/v1/password-recovery/{EMAIL}"
    )
    
    # Assertion 1: The API responds with HTTP status code 200
    assert recovery_response.status_code == 200, f"Expected status code 200, got {recovery_response.status_code}"
    
    # Assertion 2: The API response contains a JSON message 'Password recovery email sent'
    try:
        response_json = recovery_response.json()
    except ValueError:
        pytest.fail("Response was not valid JSON")
        
    assert "message" in response_json, "Response JSON does not contain 'message' key"
    assert response_json["message"] == "Password recovery email sent", f"Expected message 'Password recovery email sent', got '{response_json['message']}'"
    
    # Step 3: Verify email was sent via Mailcatcher
    # Mailcatcher might take a moment to process the email
    time.sleep(1)
    
    mailcatcher_response = requests.get(f"{MAILCATCHER_URL}/messages")
    assert mailcatcher_response.status_code == 200, f"Mailcatcher API returned status {mailcatcher_response.status_code}"
    
    try:
        messages = mailcatcher_response.json()
    except ValueError:
        pytest.fail("Mailcatcher response was not valid JSON")
        
    # Assertion 3: An email was actually sent to the correct recipient
    # Mailcatcher returns a list of messages. Each message has 'to' which is a list of recipients.
    found_email = False
    for message in messages:
        to_list = message.get("to", [])
        # 'to' can be a list of strings or a list of objects with 'address'
        recipients = []
        for recipient in to_list:
            if isinstance(recipient, str):
                recipients.append(recipient)
            elif isinstance(recipient, dict):
                recipients.append(recipient.get("address", ""))
        
        if EMAIL in recipients:
            found_email = True
            break
            
    assert found_email, f"No email found in Mailcatcher for recipient {EMAIL}"
