import pytest
import requests


def test_reset_password_with_invalid_token():
    base_url = "http://localhost:8000"

    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    token_data = login_response.json()
    access_token = token_data["access_token"]

    # Step 2: Attempt to reset password using an invalid token
    reset_url = f"{base_url}/api/v1/reset-password/"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "new_password": "changethis",
        "token": "invalid"
    }
    reset_response = requests.post(reset_url, headers=headers, json=payload)

    # Assertions based on planned_assertions
    # 1. Verify the response has HTTP status 400
    assert reset_response.status_code == 400, f"Expected status 400, got {reset_response.status_code}"

    # 2. Verify the JSON body contains a "detail" field
    response_json = reset_response.json()
    assert "detail" in response_json, "Response JSON does not contain 'detail' field"

    # 3. Verify the value of "detail" is exactly "Invalid token"
    assert response_json["detail"] == "Invalid token", f"Expected detail 'Invalid token', got '{response_json['detail']}'"
