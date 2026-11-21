import requests
import pytest

BASE_URL = "http://localhost:5000"


def test_register_user_with_valid_credentials_returns_200():
    """
    Test that registering a user with valid credentials succeeds.
    
    Requirement: Registering a user with valid credentials succeeds
    Planned Assertion: POST /users/register with a valid UserInfo body returns HTTP 200
    """
    # Prepare valid user credentials
    user_data = {
        "email": "testuser@example.com",
        "password": "SecurePassword123!"
    }
    
    # Send registration request
    response = requests.post(
        f"{BASE_URL}/users/register",
        json=user_data,
        headers={"Content-Type": "application/json"}
    )
    
    # Assert the response status code is 200
    assert response.status_code == 200, f"Expected status code 200, but got {response.status_code}"
