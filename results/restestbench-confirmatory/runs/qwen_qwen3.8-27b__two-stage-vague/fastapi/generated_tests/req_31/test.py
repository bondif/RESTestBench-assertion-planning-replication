import requests
import pytest

BASE_URL = "http://localhost:8000"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"
INCORRECT_PASSWORD = "wrongpassword123"


def get_access_token(email: str, password: str) -> str:
    response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": email,
            "password": password,
        },
    )
    assert response.status_code == 200, f"Login failed: {response.text}"
    return response.json()["access_token"]


def test_password_change_rejected_with_same_incorrect_password():
    # Step 1: Authenticate as admin to get a valid token
    token = get_access_token(ADMIN_EMAIL, ADMIN_PASSWORD)
    headers = {"Authorization": f"Bearer {token}"}

    # Step 2: Attempt to change password with the same incorrect string for current and new password
    payload = {
        "current_password": INCORRECT_PASSWORD,
        "new_password": INCORRECT_PASSWORD,
    }
    response = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json=payload,
        headers=headers,
    )

    # Assertion 1: The request should be rejected (non-2xx response)
    assert response.status_code >= 400, (
        f"Expected non-2xx response for incorrect current password, but got {response.status_code}"
    )

    # Step 3: Verify that the user's password remains unchanged by attempting to login with the original password
    # If the password had been changed, this login would fail.
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD,
        },
    )

    # Assertion 2: The user's password remains unchanged (login with original password still succeeds)
    assert login_response.status_code == 200, (
        f"Expected login with original password to succeed, but got {login_response.status_code}. "
        f"Password may have been changed incorrectly."
    )
