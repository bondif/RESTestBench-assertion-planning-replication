import pytest
import requests


def test_update_user_profile_invalid_email():
    base_url = "http://localhost:8000"

    # ---------- 1. Register ----------
    signup_url = f"{base_url}/api/v1/users/signup"
    signup_payload = {
        "email": "test58@example.com",
        "password": "validpass123",
    }
    resp = requests.post(signup_url, json=signup_payload)
    assert resp.status_code == 200, f"Signup failed: {resp.status_code} {resp.text}"
    signup_data = resp.json()
    # basic response shape
    assert isinstance(signup_data, dict)
    assert "email" in signup_data and signup_data["email"] == "test58@example.com"
    assert "id" in signup_data and isinstance(signup_data["id"], str)

    # ---------- 2. Login ----------
    login_url = f"{base_url}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": "test58@example.com",
        "password": "validpass123",
    }
    resp = requests.post(login_url, data=login_payload)
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    token_data = resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data
    access_token = token_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ---------- 3. Attempt invalid update ----------
    update_url = f"{base_url}/api/v1/users/me"
    update_payload = {"email": "invalid@"}
    resp = requests.patch(update_url, json=update_payload, headers=auth_headers)
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code} {resp.text}"
    err_body = resp.json()
    assert isinstance(err_body, dict)
    assert "detail" in err_body
    detail = err_body["detail"]
    assert isinstance(detail, list) and len(detail) > 0

    # each item should have loc, msg, type
    for item in detail:
        assert isinstance(item, dict)
        assert {"loc", "msg", "type"}.issubset(item.keys())

    # at least one error should point to the email field
    email_errors = [
        e for e in detail if any(str(part).lower() == "email" for part in e.get("loc", []))
    ]
    assert email_errors, f"No validation error for email field in response: {err_body}"
