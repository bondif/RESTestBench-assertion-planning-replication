import requests
import time
import pytest

BASE_URL = "http://localhost:8000"
MAILCATCHER_URL = "http://localhost:1080"


def test_password_recovery_sends_email():
    """
    Test that requesting password recovery works and an email is actually sent
    to the correct recipient (verified via mailcatcher at localhost:1080).
    """
    # Step 1: Create a test user via the public signup endpoint
    signup_payload = {
        "email": "test_recovery_user@example.com",
        "password": "TestPass123!",
        "full_name": "Test Recovery User"
    }
    
    signup_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload
    )
    
    # The user might already exist, so accept 200 or 400 (if already registered)
    if signup_response.status_code == 200:
        user_data = signup_response.json()
        assert "email" in user_data
        assert user_data["email"] == "test_recovery_user@example.com"
    elif signup_response.status_code == 400:
        # User already exists, that's fine
        pass
    else:
        pytest.fail(f"Unexpected signup response: {signup_response.status_code} - {signup_response.text}")
    
    # Step 2: Clear any existing emails in mailcatcher to ensure we're checking the right one
    # Mailcatcher API: DELETE /messages to clear all messages
    clear_response = requests.delete(f"{MAILCATCHER_URL}/messages")
    # Mailcatcher might not support DELETE, so we'll just proceed and check for the specific email
    
    # Step 3: Request password recovery
    recovery_email = "test_recovery_user@example.com"
    recovery_response = requests.post(
        f"{BASE_URL}/api/v1/password-recovery/{recovery_email}"
    )
    
    # Step 4: Verify the API response
    assert recovery_response.status_code == 200, f"Password recovery failed with status {recovery_response.status_code}: {recovery_response.text}"
    
    response_data = recovery_response.json()
    assert "message" in response_data, "Response should contain a 'message' field"
    assert isinstance(response_data["message"], str), "Message should be a string"
    # The message should indicate that an email was sent (or similar confirmation)
    assert len(response_data["message"]) > 0, "Message should not be empty"
    
    # Step 5: Wait a bit for the email to be sent and received by mailcatcher
    time.sleep(2)
    
    # Step 6: Verify the email was received by mailcatcher
    # Mailcatcher API: GET /messages to list all messages
    mailcatcher_response = requests.get(f"{MAILCATCHER_URL}/messages")
    assert mailcatcher_response.status_code == 200, f"Mailcatcher API failed: {mailcatcher_response.status_code}"
    
    messages = mailcatcher_response.json()
    assert isinstance(messages, list), "Mailcatcher should return a list of messages"
    
    # Find the password recovery email
    recovery_email_found = False
    for message in messages:
        # Check if this is a password recovery email sent to our test user
        to_address = message.get("to", "")
        subject = message.get("subject", "")
        
        # The email should be sent to the recovery email address
        if recovery_email in to_address:
            # Check if it's a password recovery email (subject or content should indicate this)
            if "password" in subject.lower() or "reset" in subject.lower() or "recover" in subject.lower():
                recovery_email_found = True
                # Verify the email structure
                assert "id" in message, "Email message should have an id"
                assert "from" in message, "Email message should have a from address"
                assert "to" in message, "Email message should have a to address"
                assert "subject" in message, "Email message should have a subject"
                assert "body" in message, "Email message should have a body"
                
                # Verify the recipient is correct
                assert recovery_email in message["to"], f"Email should be sent to {recovery_email}, but was sent to {message['to']}"
                
                # Verify the email body contains a reset link or token
                body = message["body"]
                assert len(body) > 0, "Email body should not be empty"
                # The email should contain some form of reset link or token
                assert "http" in body.lower() or "token" in body.lower() or "reset" in body.lower(), \
                    "Email body should contain a reset link or token"
                break
    
    assert recovery_email_found, f"No password recovery email found for {recovery_email} in mailcatcher. Messages: {messages}"
