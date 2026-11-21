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
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    token_data = login_response.json()
    access_token = token_data["access_token"]

    # Step 2: Invoke the update own password operation with current_password == new_password
    update_password_url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    payload = {
        "current_password": SUPERUSER_PASSWORD,
        "new_password": SUPERUSER_PASSWORD,
    }
    response = requests.patch(update_password_url, headers=headers, json=payload)

    # Planned assertions
    assert response.status_code == 400, f"Expected status 400, got {response.status_code}"
    body = response.json()
    assert "detail" in body, "Response body missing 'detail' field"
    assert body["detail"] == "New password cannot be the same as the current one", (
        f"Expected detail 'New password cannot be the same as the current one', got {body['detail']!r}"
    )
