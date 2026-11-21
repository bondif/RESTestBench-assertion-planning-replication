import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_password_too_long():
    """
    User registration must reject passwords longer than 128 characters.
    This test uses a password of exactly 129 characters and expects the
    request to be rejected.
    """
    # Generate a unique email to avoid conflicts with existing users
    unique_email = f"{uuid.uuid4()}@example.com"

    # Create a password with exactly 129 characters
    password = "a" * 129  # 129 characters long

    payload = {
        "email": unique_email,
        "password": password,
        # "full_name" is optional; omitted for simplicity
    }

    response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=10,
    )

    # The registration should be rejected because the password exceeds the allowed length.
    # According to the API spec, validation errors return HTTP 422.
    assert response.status_code == 422, (
        f"Expected status code 422 for password length >128, got {response.status_code}"
    )
