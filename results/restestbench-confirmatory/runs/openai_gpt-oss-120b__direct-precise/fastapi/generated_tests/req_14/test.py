import pytest
import requests


BASE_URL = "http://localhost:8000"
LOGIN_ENDPOINT = f"{BASE_URL}/api/v1/login/access-token"
TEST_TOKEN_ENDPOINT = f"{BASE_URL}/api/v1/login/test-token"


def test_superuser_login_and_test_token():
    # Step 1: Authenticate as superuser and obtain access token
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(LOGIN_ENDPOINT, data=login_payload)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    login_json = login_response.json()
    assert isinstance(login_json, dict), "Login response is not a JSON object"
    assert "access_token" in login_json, "Login response missing 'access_token'"
    access_token = login_json["access_token"]
    assert isinstance(access_token, str) and access_token, "'access_token' is not a non‑empty string"

    # Step 2: Call the test-token endpoint using the obtained token
    headers = {"Authorization": f"Bearer {access_token}"}
    test_response = requests.post(TEST_TOKEN_ENDPOINT, headers=headers)
    assert test_response.status_code == 200, f"Test token endpoint failed with status {test_response.status_code}"
    test_json = test_response.json()
    assert isinstance(test_json, dict), "Test token response is not a JSON object"
    assert "email" in test_json, "Test token response missing 'email' field"
    email = test_json["email"]
    assert isinstance(email, str), "'email' field is not a string"
    assert email == "admin@example.com", f"Expected email 'admin@example.com', got '{email}'"
