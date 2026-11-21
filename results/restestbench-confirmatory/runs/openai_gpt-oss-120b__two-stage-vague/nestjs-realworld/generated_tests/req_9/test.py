import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def random_str() -> str:
    """Generate a short random string."""
    return uuid.uuid4().hex[:8]


@pytest.fixture(scope="function")
def existing_user():
    """
    Create a user that will be used to test duplicate constraints.
    Returns the payload of the created user.
    """
    username = f"user_{random_str()}"
    email = f"{random_str()}@example.com"
    password = "Password123!"

    payload = {"user": {"username": username, "email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    # Ensure the user was created successfully (status 200 or 201)
    assert resp.status_code in (200, 201), f"Setup failed, got {resp.status_code}"
    return {"username": username, "email": email, "password": password}


def test_user_creation_duplicate_constraints(existing_user):
    """
    Verify that creating a user with a duplicate username, duplicate email,
    or both results in a 422 validation error.
    """
    # Base payload for a new user (different from the existing one)
    new_username = f"user_{random_str()}"
    new_email = f"{random_str()}@example.com"
    password = "Password123!"

    # 1. Duplicate username (different email)
    dup_username_payload = {
        "user": {
            "username": existing_user["username"],
            "email": new_email,
            "password": password,
        }
    }
    resp_dup_username = requests.post(f"{BASE_URL}/users", json=dup_username_payload)
    assert resp_dup_username.status_code == 422, (
        f"Expected 422 for duplicate username, got {resp_dup_username.status_code}"
    )

    # 2. Duplicate email (different username)
    dup_email_payload = {
        "user": {
            "username": new_username,
            "email": existing_user["email"],
            "password": password,
        }
    }
    resp_dup_email = requests.post(f"{BASE_URL}/users", json=dup_email_payload)
    assert resp_dup_email.status_code == 422, (
        f"Expected 422 for duplicate email, got {resp_dup_email.status_code}"
    )

    # 3. Both username and email duplicate
    both_dup_payload = {
        "user": {
            "username": existing_user["username"],
            "email": existing_user["email"],
            "password": password,
        }
    }
    resp_both_dup = requests.post(f"{BASE_URL}/users", json=both_dup_payload)
    assert resp_both_dup.status_code == 422, (
        f"Expected 422 for duplicate username and email, got {resp_both_dup.status_code}"
    )
