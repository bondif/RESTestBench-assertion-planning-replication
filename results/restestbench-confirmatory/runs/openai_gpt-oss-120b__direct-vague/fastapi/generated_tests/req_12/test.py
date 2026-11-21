import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_login_access_token_success():
    """
    Verify that a valid access token is returned for the admin user.
    """
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }

    response = requests.post(login_url, data=payload)

    # Status code must be 200 OK
    assert response.status_code == 200, f"Unexpected status code: {response.status_code}"

    # Response must be JSON and contain the expected fields
    try:
        data = response.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")

    # access_token must exist, be a non‑empty string, and look like a JWT
    assert "access_token" in data, "Missing 'access_token' in response"
    access_token = data["access_token"]
    assert isinstance(access_token, str), "'access_token' is not a string"
    assert access_token, "'access_token' is empty"

    # Simple JWT structure check (header.payload.signature)
    parts = access_token.split(".")
    assert len(parts) == 3, f"'access_token' does not appear to be a JWT: {access_token}"

    # token_type must exist and be 'bearer' (case‑insensitive)
    assert "token_type" in data, "Missing 'token_type' in response"
    token_type = data["token_type"]
    assert isinstance(token_type, str), "'token_type' is not a string"
    assert token_type.lower() == "bearer", f"Unexpected token_type: {token_type}"
