import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_me_endpoint():
    # Step 1: Obtain an access token for the superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(login_url, data=login_payload)

    # Structural precondition: login request must succeed
    assert login_response.status_code == 200, "Login request failed"

    token_data = login_response.json()
    assert "access_token" in token_data, "Token not present in login response"

    access_token = token_data["access_token"]

    # Step 2: Retrieve the current user's profile using the token
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {access_token}"}
    me_response = requests.get(me_url, headers=headers)

    # Structural precondition: profile request must succeed
    assert me_response.status_code == 200, "Fetching /me failed"

    # Ensure the response body is present (non‑empty)
    assert me_response.content, "Response body is empty"
