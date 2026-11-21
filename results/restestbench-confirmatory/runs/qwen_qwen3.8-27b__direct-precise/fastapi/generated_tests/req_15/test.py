import requests
import time
import pytest

API_BASE_URL = "http://localhost:8000"
MAILCATCHER_URL = "http://localhost:1080"


def test_password_recovery_email_sent():
    """
    Test that:
    1. A user can be registered via POST /api/v1/users/signup
    2. A password recovery email can be requested via POST /api/v1/password-recovery/{email}
    3. The API responds with HTTP 200 and message 'Password recovery email sent'
    4. An email was actually sent to the correct recipient (verified via mailcatcher)
    """
    email = "test15@example.com"
    password = "testpass123"
    full_name = "Test User 15"

    # Step 1: Register a new user
    signup_url = f"{API_BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    
    signup_response = requests.post(signup_url, json=signup_payload)
    
    # Verify signup was successful
    assert signup_response.status_code == 200, f"Signup failed with status {signup_response.status_code}: {signup_response.text}"
    
    signup_data = signup_response.json()
    assert "email" in signup_data, "Signup response missing 'email' field"
    assert signup_data["email"] == email, f"Signup response email mismatch: expected {email}, got {signup_data['email']}"
    assert "id" in signup_data, "Signup response missing 'id' field"

    # Step 2: Request password recovery email
    recovery_url = f"{API_BASE_URL}/api/v1/password-recovery/{email}"
    recovery_response = requests.post(recovery_url)
    
    # Verify recovery request was successful
    assert recovery_response.status_code == 200, f"Password recovery failed with status {recovery_response.status_code}: {recovery_response.text}"
    
    recovery_data = recovery_response.json()
    assert "message" in recovery_data, "Recovery response missing 'message' field"
    assert recovery_data["message"] == "Password recovery email sent", f"Unexpected message: {recovery_data['message']}"

    # Step 3: Verify email was sent via mailcatcher
    # Wait a bit for the email to be processed
    time.sleep(2)
    
    mailcatcher_messages_url = f"{MAILCATCHER_URL}/messages"
    mailcatcher_response = requests.get(mailcatcher_messages_url)
    
    assert mailcatcher_response.status_code == 200, f"Mailcatcher API failed with status {mailcatcher_response.status_code}"
    
    messages = mailcatcher_response.json()
    
    # Find the email sent to our test user
    found_email = False
    for message in messages:
        # Check if the email was sent to our test user
        to_address = message.get("to", "")
        if isinstance(to_address, list):
            to_address = to_address[0] if to_address else ""
        
        if email in str(to_address):
            found_email = True
            # Verify the email content contains relevant information
            subject = message.get("subject", "")
            body = message.get("body", "")
            
            # The email should contain some reference to password recovery
            assert "password" in subject.lower() or "recovery" in subject.lower() or "reset" in subject.lower(), \
                f"Email subject does not mention password recovery: {subject}"
            
            break
    
    assert found_email, f"No email found for {email} in mailcatcher. Messages: {messages}"
