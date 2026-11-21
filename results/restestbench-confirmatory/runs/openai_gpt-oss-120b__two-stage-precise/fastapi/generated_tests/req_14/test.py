import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_login_and_test_token():
    # Step 1: Obtain access token using superuser credentials
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(login_url, data=login_payload)

    # Assertion 1: login returns HTTP 200 and contains an access_token
    assert login_response.status_code == 200, f"Unexpected status code {login_response.status_code}"
    login_json = login_response.json()
    assert "access_token" in login_json, "Response JSON does not contain 'access_token'"

    access_token = login_json["access_token"]

    # Step 2: Call the test-token endpoint with the obtained token
    test_token_url = f"{BASE_URL}/api/v1/login/test-token"
    headers = {"Authorization": f"Bearer {access_token}"}
    test_token_response = requests.post(test_token_url, headers=headers)

    # Assertion 2: test-token returns HTTP 200 and email matches the superuser
    assert test_token_response.status_code == 200, f"Unexpected status code {test_token_response.status_code}"
    test_token_json = test_token_response.json()
    assert test_token_json.get("email") == "admin@example.com", (
        f"Expected email 'admin@example.com', got {test_token_json.get('email')}"
    )
