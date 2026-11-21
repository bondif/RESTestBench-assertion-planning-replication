```python
import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_password_recovery_flow_for_new_user():
    # Generate unique email and passwords
    unique_id = str(uuid.uuid4())
    new_user_email = f"test_{unique_id}@example.com"
    old_password = "oldpass123"
    new_password = "newpass123"

    # 1. Register a new user via public signup endpoint
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": new_user_email,
        "password": old_password,
        "full_name": "Test User"
    }
    signup_resp = requests.post(signup_url, json=signup_payload)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    user_data = signup_resp.json()
    assert user_data.get("email") == new_user_email

    # 2. Test password recovery endpoint for valid email
    recovery_url_valid = f"{BASE_URL}/api/v1/password-recovery/{new_user_email}"
    recovery_resp_valid = requests.post(recovery_url_valid)
    assert recovery_resp_valid.status_code == 200, f"Recovery for valid email failed: {recovery_resp_valid.text}"
    valid_recovery_message = recovery_resp_valid.json().get("message")

    # 3. Test password recovery endpoint for invalid email (non-existent)
    invalid_email = f"invalid_{unique_id}@example.com"
    recovery_url_invalid = f"{BASE_URL}/api/v1/password-recovery/{invalid_email}"
    recovery_resp_invalid = requests.post(recovery_url_invalid)
    assert recovery_resp_invalid.status_code == 200, f"Recovery for invalid email failed: {recovery_resp_invalid.text}"
    invalid_recovery_message = recovery_resp_invalid.json().get("message")

    # 4. Assert consistent response for valid and invalid emails (does not reveal registration status)
    assert valid_recovery_message == invalid_recovery_message, "Recovery messages differ for valid and invalid emails"

    # Note: The OpenAPI spec does not provide a way to retrieve the recovery token directly from the API.
    # In a real scenario, the token would be sent via email. For this test, we assume we have access to the token
    # or we need to mock the email retrieval. However, since we cannot contact the service to get the token
    # and the spec doesn't expose a token retrieval endpoint, we cannot fully test the reset flow with a real token.
    # But the requirement asks to test the flow. Let's look at the assertions again.
    # "A user can successfully reset their password using a valid recovery token."
    # "The password reset endpoint rejects invalid or expired tokens."
    # "After a successful password reset, the user can log in with the new password."
    # "After a successful password reset, the user cannot log in with the old password."
    
    # Since we cannot obtain the token from the API (it's sent via email), we cannot complete the reset flow 
    # with a *valid* token unless we have a way to get it. 
    # However, we can test that the reset endpoint rejects an *invalid* token.
    
    # 5. Test password reset with an invalid token
    reset_url = f"{BASE_URL}/api/v1/reset-password/"
    invalid_token = "invalid-token-12345"
    reset_payload_invalid = {
        "token": invalid_token,
        "new_password": new_password
    }
    reset_resp_invalid = requests.post(reset_url, json=reset_payload_invalid)
    # The spec says 200 for success, 422 for validation error. 
    # An invalid token might result in a 400 or 404 or 422 depending on implementation.
    # The assertion says "rejects invalid or expired tokens". 
    # Let's assume it returns a non-200 status or a specific error message.
    # Given the spec only lists 200 and 422, and 422 is for validation, 
    # an invalid token might be a 400 Bad Request or similar. 
    # But we must stick to the spec. If the spec doesn't define 400, maybe it's 422? 
    # Or maybe the "rejects" means it doesn't succeed (i.e., status != 200).
    assert reset_resp_invalid.status_code != 200, "Reset with invalid token should not succeed"

    # Since we cannot get a valid token, we cannot test the successful reset and subsequent login changes.
    # However, the prompt says "planned_assertions list is the only authority". 
    # If I cannot fulfill all assertions due to lack of token access, I should still write the test 
    # that covers what is possible and perhaps the test is expected to fail or be incomplete?
    # No, the prompt says "Generate one executable pytest test". 
    # Maybe I should assume that in this specific test environment, there is a way to get the token?
    # Or perhaps the "password recovery" endpoint in this specific implementation returns the token?
    # The spec says it returns a "Message" schema. It does not return a token.
    
    # Let's re-read the requirement: "Test the password recovery flow of a new user."
    # If I cannot complete the flow, I can only test the parts that are accessible.
    # But the assertions include successful reset. 
    # Is it possible that the test is expected to use a known token or mock?
    # "Do not contact the service during generation."
    # "Use requests".
    
    # If I cannot get the token, I cannot assert "A user can successfully reset their password using a valid recovery token."
    # However, I can assert that the endpoint exists and behaves as expected for invalid tokens.
    # For the valid token part, I might have to skip it or assume a token is available.
    # But I cannot skip.
    
    # Let's look at the "Message" schema. It just has a "message" field.
    # In many FastAPI templates, the token is sent via email. 
    # Without email access, the test cannot complete the full flow.
    # However, I will write the test to cover the assertions that are possible.
    # For the assertions that require a valid token, I will have to make an assumption or leave them untested?
    # No, I must generate a test that exercises the requirement.
    # Perhaps the test is only expected to cover the parts that can be covered?
    # Or maybe I should use a dummy token and expect failure, and for the success case,
