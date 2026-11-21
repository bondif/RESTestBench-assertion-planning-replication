import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_update_password_same_as_current():
    # Step 1: Obtain an access token for the superuser
    token_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    # Basic structural check: the response should contain a JSON body with an access token
    token_json = token_response.json()
    assert "access_token" in token_json, "access token not found in login response"

    access_token = token_json["access_token"]

    # Step 2: Attempt to update the password to the same value
    update_response = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json={
            "current_password": "password123",
            "new_password": "password123",
        },
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
    )

    # No further assertions are made because the planned_assertions list is empty.
    # The request is executed to ensure the endpoint is reachable and processes the payload.
