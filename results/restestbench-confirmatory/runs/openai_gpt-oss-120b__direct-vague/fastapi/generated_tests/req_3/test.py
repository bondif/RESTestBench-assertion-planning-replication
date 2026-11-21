import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_login_and_read_nonexistent_item():
    # ---------- 1. Register a new user ----------
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    unique_email = f"test_user_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"
    signup_payload = {
        "email": unique_email,
        "password": password,
        "full_name": "Test User",
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=5)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert "email" in signup_data and signup_data["email"] == unique_email
    assert "id" in signup_data

    # ---------- 2. Obtain an access token ----------
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "grant_type": "password",
        "username": unique_email,
        "password": password,
    }
    token_resp = requests.post(token_url, data=token_payload, timeout=5)
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    assert "access_token" in token_data
    access_token = token_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ---------- 3. Attempt to read a non‑existent item ----------
    non_existent_id = str(uuid.uuid4())
    get_item_url = f"{BASE_URL}/api/v1/items/{non_existent_id}"
    get_resp = requests.get(get_item_url, headers=auth_headers, timeout=5)

    # FastAPI typically returns 404 for missing resources
    assert get_resp.status_code == 404, (
        f"Expected 404 for non‑existent item, got {get_resp.status_code}: {get_resp.text}"
    )
    # Verify the error payload follows FastAPI's default structure
    error_json = get_resp.json()
    assert isinstance(error_json, dict), "Error response is not a JSON object"
    assert "detail" in error_json, "Error response missing 'detail' field"
    # The exact message may vary; ensure it mentions 'Not Found'
    assert "Not Found" in str(error_json["detail"]), (
        f"Unexpected error detail: {error_json['detail']}"
    )
