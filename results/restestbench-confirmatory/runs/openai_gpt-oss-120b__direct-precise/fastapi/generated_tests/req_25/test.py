import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_normal_user_cannot_access_other_user():
    # ---------- 1. Register a new normal user ----------
    email = f"testuser_{uuid.uuid4()}@example.com"
    password = "TestPass123!"
    full_name = "Test User"

    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email,
            "password": password,
            "full_name": full_name,
        },
        timeout=10,
    )
    assert register_resp.status_code == 200, f"Unexpected status {register_resp.status_code}"
    register_data = register_resp.json()
    assert isinstance(register_data, dict)
    assert "id" in register_data and isinstance(register_data["id"], str)
    assert register_data["email"] == email

    # ---------- 2. Obtain an access token ----------
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email,
            "password": password,
        },
        timeout=10,
    )
    assert token_resp.status_code == 200, f"Login failed with {token_resp.status_code}"
    token_data = token_resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data and isinstance(token_data["access_token"], str)
    access_token = token_data["access_token"]

    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ---------- 3. Attempt to retrieve a different user ----------
    random_user_id = str(uuid.uuid4())
    # Ensure the random UUID is not the same as the registered user (extremely unlikely)
    assert random_user_id != register_data["id"]

    get_resp = requests.get(
        f"{BASE_URL}/api/v1/users/{random_user_id}",
        headers=auth_headers,
        timeout=10,
    )
    # Expected forbidden response
    assert get_resp.status_code == 403, f"Expected 403, got {get_resp.status_code}"
    expected_body = {"detail": "The user doesn't have enough privileges"}
    assert get_resp.json() == expected_body
