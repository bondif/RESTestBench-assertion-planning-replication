import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_admin_retrieves_own_profile():
    # 1. Obtain an access token for the superuser
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    # Structural precondition: the request succeeded and returned JSON with an access token
    token_resp.raise_for_status()
    token_data = token_resp.json()
    access_token = token_data.get("access_token")
    assert access_token, "Access token not found in login response"

    # 2. Use the token to retrieve the current user's profile
    profile_resp = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    # Structural precondition: the profile request succeeded
    profile_resp.raise_for_status()
    # No further assertions are made because the planned_assertions list is empty.
