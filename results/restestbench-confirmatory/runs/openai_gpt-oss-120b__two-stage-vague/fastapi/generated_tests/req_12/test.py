import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_login_access_token_returns_token():
    """
    Confirm login works and returns a valid access token for
    admin@example.com / password123.
    """
    url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }

    response = requests.post(url, data=payload)

    # Expected behavior from the planned assertions
    assert response.status_code == 200, "Login should succeed with status 200"

    json_body = response.json()
    assert "access_token" in json_body, "Response JSON must contain 'access_token'"
    access_token = json_body["access_token"]
    assert isinstance(access_token, str) and access_token, "'access_token' must be a non‑empty string"
