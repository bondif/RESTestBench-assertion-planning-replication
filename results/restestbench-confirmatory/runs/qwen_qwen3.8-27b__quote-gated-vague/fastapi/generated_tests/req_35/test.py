import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_register_user_with_existing_email_rejected():
    # Generate a unique email to ensure it's not already in the system
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    password = "password123"
    full_name = "Test User"

    # First, register the user with the unique email
    register_payload = {
        "email": unique_email,
        "password": password,
        "full_name": full_name
    }

    response1 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload
    )

    # Assert that the first registration was successful
    assert response1.status_code == 200, f"First registration failed with status {response1.status_code}: {response1.text}"

    # Now, try to register another user with the same email
    response2 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload
    )

    # Assert that the second registration was rejected
    assert response2.status_code != 200, "Second registration with existing email should have been rejected"
