import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_reset_password_with_invalid_token():
    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 2: Attempt to reset password using an invalid token
    reset_url = f"{BASE_URL}/api/v1/reset-password/"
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
    # 1. The response from the reset-password operation has HTTP status 400.
    assert reset_response.status_code == 400, f"Expected status 400, got {reset_response.status_code}"
    
    # 2. The JSON body of the reset-password response contains a 'detail' field.
    response_json = reset_response.json()
    assert "detail" in response_json, "Response JSON does not contain 'detail' field"
    
    # 3. The value of the 'detail' field in the reset-password response is exactly 'Invalid token'.
    assert response_json["detail"] == "Invalid token", f"Expected detail to be 'Invalid token', got '{response_json['detail']}'"
