import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_cannot_change_password_to_current():
    # --- Step 1: Obtain an access token for the superuser ---
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    # Structural precondition: login must succeed
    assert token_resp.status_code == 200, "Login failed, cannot obtain token"
    token_data = token_resp.json()
    access_token = token_data["access_token"]

    # --- Step 2: Attempt to change password to the same current password ---
    change_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json={
            "current_password": "password123",
            "new_password": "password123",
        },
        headers={"Authorization": f"Bearer {access_token}"},
    )

    # Planned assertion: API should reject unchanged password with a 422 validation error
    assert change_resp.status_code == 422
