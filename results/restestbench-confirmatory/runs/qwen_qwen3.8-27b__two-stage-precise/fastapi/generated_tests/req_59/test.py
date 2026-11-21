import pytest
import requests


def test_invalid_uuid_returns_422():
    base_url = "http://localhost:8000"

    # Step 1: Login as superuser to get token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assertion 1: Login returns 200 and contains access_token
    assert login_response.status_code == 200
    login_json = login_response.json()
    assert "access_token" in login_json
    access_token = login_json["access_token"]

    # Step 2: Attempt to GET /api/v1/users/not-a-uuid with the token
    user_url = f"{base_url}/api/v1/users/not-a-uuid"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    user_response = requests.get(user_url, headers=headers)

    # Assertion 2: GET with invalid UUID returns 422
    assert user_response.status_code == 422
