import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture
def client():
    """Create a requests session for the test."""
    with requests.Session() as s:
        yield s


def test_update_password_validation_error(client):
    # 1. Register a new user
    signup_payload = {
        "email": "test52@example.com",
        "password": "oldpass123",
    }
    signup_resp = client.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
    )
    # Planned assertion: signup returns HTTP 200
    assert signup_resp.status_code == 200

    # 2. Log in to obtain an access token
    login_payload = {
        "username": "test52@example.com",
        "password": "oldpass123",
    }
    login_resp = client.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,  # form‑encoded as required by the spec
    )
    # Planned assertions: login returns HTTP 200 and includes an access token
    assert login_resp.status_code == 200
    login_json = login_resp.json()
    assert "access_token" in login_json

    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 3. Attempt to update the password with an invalid current_password (7 chars)
    password_payload = {
        "current_password": "1234567",   # exactly 7 characters, violates minLength=8
        "new_password": "newpass123",   # valid new password
    }
    pwd_resp = client.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json=password_payload,
        headers=auth_headers,
    )
    # Planned assertion: the request returns HTTP 422 (validation error)
    assert pwd_resp.status_code == 422
