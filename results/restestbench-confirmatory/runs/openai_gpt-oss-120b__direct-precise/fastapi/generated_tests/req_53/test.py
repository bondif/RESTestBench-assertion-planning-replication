import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_create_item_validation_error():
    # ---------- 1. Register a new user ----------
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test53@example.com",
        "password": "validpass123"
    }
    signup_resp = requests.post(signup_url, json=signup_payload)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    # Verify expected fields in signup response
    assert isinstance(signup_data, dict)
    assert "email" in signup_data and signup_data["email"] == "test53@example.com"
    assert "id" in signup_data and isinstance(signup_data["id"], str)

    # ---------- 2. Login to obtain access token ----------
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "test53@example.com",
        "password": "validpass123"
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert isinstance(login_data, dict)
    assert "access_token" in login_data and isinstance(login_data["access_token"], str)
    token = login_data["access_token"]

    # ---------- 3. Attempt to create an item with empty title ----------
    items_url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    item_payload = {
        "title": "",                     # Invalid: empty string violates minLength=1
        "description": "Test description"
    }
    item_resp = requests.post(items_url, json=item_payload, headers=headers)

    # Expected validation error
    assert item_resp.status_code == 422, f"Expected 422, got {item_resp.status_code}: {item_resp.text}"
    error_body = item_resp.json()
    assert isinstance(error_body, dict)
    assert "detail" in error_body
    detail = error_body["detail"]
    assert isinstance(detail, list) and len(detail) > 0

    # Each entry should contain loc, msg, type
    for err in detail:
        assert isinstance(err, dict)
        assert {"loc", "msg", "type"}.issubset(err.keys())

    # At least one error must refer to the 'title' field
    title_errors = [
        err for err in detail
        if any(part == "title" for part in err["loc"])
    ]
    assert title_errors, "No validation error for 'title' field found"
