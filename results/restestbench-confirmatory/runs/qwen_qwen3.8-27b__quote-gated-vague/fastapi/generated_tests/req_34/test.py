import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_register_new_user():
    """
    Test that registering a new user via the public signup endpoint succeeds.
    """
    # Generate a unique email to avoid conflicts
    unique_id = uuid.uuid4().hex
    email = f"test_{unique_id}@example.com"
    password = "password123"
    full_name = "Test User"

    payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }

    response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload
    )

    # Assert that the registration was successful
    assert response.status_code == 200, f"Expected status code 200, but got {response.status_code}"

    # Verify the response structure matches UserPublic schema
    data = response.json()
    assert "email" in data, "Response should contain 'email' field"
    assert "id" in data, "Response should contain 'id' field"
    assert data["email"] == email, "Returned email should match the registered email"
