import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def user_credentials():
    """Credentials for the test user."""
    return {
        "username": "logintest1",
        "email": "logintest1@test.com",
        "password": "correctpass123",
    }


def test_user_login_flow(user_credentials):
    # 1. Register a new user
    register_payload = {
        "user": {
            "username": user_credentials["username"],
            "email": user_credentials["email"],
            "password": user_credentials["password"],
        }
    }
    requests.post(
        f"{BASE_URL}/users",
        json=register_payload,
        headers={"Content-Type": "application/json"},
    )

    # 2. Successful login with correct password
    login_success_payload = {
        "user": {
            "email": user_credentials["email"],
            "password": user_credentials["password"],
        }
    }
    requests.post(
        f"{BASE_URL}/users/login",
        json=login_success_payload,
        headers={"Content-Type": "application/json"},
    )

    # 3. Failed login with wrong password
    login_fail_payload = {
        "user": {
            "email": user_credentials["email"],
            "password": "wrongpass456",
        }
    }
    requests.post(
        f"{BASE_URL}/users/login",
        json=login_fail_payload,
        headers={"Content-Type": "application/json"},
    )
