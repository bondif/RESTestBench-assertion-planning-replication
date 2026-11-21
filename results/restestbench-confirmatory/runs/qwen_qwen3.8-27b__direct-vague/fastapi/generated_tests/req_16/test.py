import pytest
import requests


def test_password_recovery_for_non_existing_user_gets_rejected():
    """
    Test that recovering a password for a non-existing user gets rejected.
    
    The requirement states that password recovery for a non-existing user should be rejected.
    Based on the OpenAPI spec, the endpoint /api/v1/password-recovery/{email} returns:
    - 200: Successful Response (Message schema)
    - 422: Validation Error
    
    For a non-existing user, the API should reject the request. This could be:
    - A 404 Not Found
    - A 400 Bad Request
    - Or some other 4xx error indicating rejection
    
    However, looking at the OpenAPI spec, only 200 and 422 are documented.
    In many implementations, to prevent user enumeration, the API might return 200 
    with a generic message even for non-existing users. But the requirement says
    "gets rejected", which implies a non-success response.
    
    Let's test with a clearly non-existing email and expect a rejection (4xx status).
    """
    base_url = "http://localhost:8000"
    non_existing_email = "nonexistent_user_12345@example.com"
    
    url = f"{base_url}/api/v1/password-recovery/{non_existing_email}"
    
    response = requests.post(url)
    
    # The requirement says "gets rejected", so we expect a 4xx status code
    # Common rejection codes: 400, 404, 422
    # Since the spec only documents 200 and 422, and 422 is for validation errors,
    # a non-existing user might result in a 404 or 400.
    # Let's assert that it's NOT a 200 success response.
    assert response.status_code != 200, f"Expected rejection for non-existing user, but got 200. Response: {response.text}"
    
    # It should be a client error (4xx)
    assert 400 <= response.status_code < 500, f"Expected 4xx status code for rejection, but got {response.status_code}. Response: {response.text}"
