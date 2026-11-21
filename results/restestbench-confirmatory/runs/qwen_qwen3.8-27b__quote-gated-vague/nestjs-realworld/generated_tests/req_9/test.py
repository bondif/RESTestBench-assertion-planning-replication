import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def test_user_creation_rejects_duplicate_username_or_email():
    unique_suffix = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_suffix}"
    email = f"test_{unique_suffix}@example.com"
    password = "password123"

    # Create the initial user
    create_user_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    response = requests.post(f"{BASE_URL}/users", json=create_user_payload)
    assert response.status_code == 201, f"Initial user creation failed: {response.text}"

    # Test duplicate username
    duplicate_username_payload = {
        "user": {
            "username": username,
            "email": f"other_{unique_suffix}@example.com",
            "password": password
        }
    }
    response_dup_username = requests.post(f"{BASE_URL}/users", json=duplicate_username_payload)
    assert response_dup_username.status_code == 422, f"Duplicate username was not rejected: {response_dup_username.text}"

    # Test duplicate email
    duplicate_email_payload = {
        "user": {
            "username": f"otheruser_{unique_suffix}",
            "email": email,
            "password": password
        }
    }
    response_dup_email = requests.post(f"{BASE_URL}/users", json=duplicate_email_payload)
    assert response_dup_email.status_code == 422, f"Duplicate email was not rejected: {response_dup_email.text}"
