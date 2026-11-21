import pytest
import requests
import uuid


def test_register_user_with_valid_credentials_succeeds():
    """
    Test that registering a user with valid credentials succeeds.
    
    According to the requirement:
    - Registering a user with valid credentials should succeed
    - The API should return a 200 status code for successful registration
    """
    base_url = "http://localhost:5000"
    
    # Generate unique email to avoid conflicts with existing users
    unique_id = str(uuid.uuid4())
    email = f"test_user_{unique_id}@example.com"
    password = "SecurePass123!"
    
    # Prepare the registration payload
    registration_data = {
        "email": email,
        "password": password
    }
    
    # Send the registration request
    response = requests.post(
        f"{base_url}/users/register",
        json=registration_data,
        headers={"Content-Type": "application/json"}
    )
    
    # Assert that the registration was successful
    assert response.status_code == 200, f"Expected status code 200, but got {response.status_code}. Response: {response.text}"
    
    # Verify that the response is valid (even if empty body, status 200 indicates success)
    # The OpenAPI spec doesn't specify a response body for 200, so we just check status code
    # But let's also verify it's not an error response
    assert response.status_code != 400, "Registration should not return 400 for valid credentials"
    assert response.status_code != 401, "Registration should not return 401 for valid credentials"
