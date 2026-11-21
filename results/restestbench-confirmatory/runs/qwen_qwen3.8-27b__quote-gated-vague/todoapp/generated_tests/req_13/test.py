import requests
import pytest

BASE_URL = "http://localhost:5000"


def test_register_user_with_valid_credentials_returns_200():
    """
    Test that registering a user with valid credentials returns a 200 status code.
    """
    # Generate a unique email to avoid conflicts
    import uuid
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    password = "SecurePass123!"

    payload = {
        "email": unique_email,
        "password": password
    }

    response = requests.post(
        f"{BASE_URL}/users/register",
        json=payload,
        headers={"Content-Type": "application/json"}
    )

    # Assert the response status code is 200
    assert response.status_code == 200, f"Expected status code 200, but got {response.status_code}"
