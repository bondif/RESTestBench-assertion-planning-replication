import requests
import pytest

BASE_URL = "http://localhost:8000"
SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"


def test_update_own_password_same_as_current_returns_400():
    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": SUPERUSER_EMAIL,
        "password": SUPERUSER_PASSWORD,
    }
    login_response = requests.post(login_url, data=login_payload)

    # Assertions for login operation
    assert login_response.status_code == 200, (
        f"Expected login status code 200, got {login_response.status_code}"
    )
    login_json = login_response.json()
    assert "access_token" in login_json, (
        "Login response JSON does not contain 'access_token' field"
    )
    access_token = login_json["access_token"]

    # Step 2: Invoke update own password operation with same current and new password
    update_password_url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    update_payload = {
        "current_password": SUPERUSER_PASSWORD,
        "new_password": SUPERUSER_PASSWORD,
    }
    update_response = requests.patch(update_password_url, headers=headers, json=update_payload)

    # Assertions for update own password operation
    assert update_response.status_code == 400, (
        f"Expected update password status code 400, got {update_response.status_code}"
    )
    update_json = update_response.json()
    assert "detail" in update_json, (
        "Update password response JSON does not contain 'detail' field"
    )
    assert update_json["detail"] == "New password cannot be the same as the current one", (
        f"Expected detail to be 'New password cannot be the same as the current one', "
        f"got '{update_json['detail']}'"
    )
