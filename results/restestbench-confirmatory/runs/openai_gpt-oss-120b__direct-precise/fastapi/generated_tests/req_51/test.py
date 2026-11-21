import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_update_password_exceeds_max_length():
    # ---------- 1. Register ----------
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    email = "test51@example.com"
    old_password = "oldpass123"
    signup_payload = {"email": email, "password": old_password}
    resp = requests.post(signup_url, json=signup_payload)
    assert resp.status_code == 200, f"Signup failed: {resp.status_code} {resp.text}"
    signup_data = resp.json()
    assert isinstance(signup_data, dict)
    assert signup_data.get("email") == email
    assert "id" in signup_data

    # ---------- 2. Login ----------
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {"username": email, "password": old_password}
    resp = requests.post(login_url, data=login_payload)
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    token_data = resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data
    access_token = token_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ---------- 3. Attempt password update with too‑long new password ----------
    password_url = f"{BASE_URL}/api/v1/users/me/password"
    too_long_password = "a" * 129  # exactly 129 characters
    pwd_payload = {
        "current_password": old_password,
        "new_password": too_long_password,
    }
    resp = requests.patch(password_url, json=pwd_payload, headers=auth_headers)
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code} {resp.text}"
    err_body = resp.json()
    assert isinstance(err_body, dict)
    assert "detail" in err_body
    assert isinstance(err_body["detail"], list)
    # At least one validation error should mention the max length constraint (40 chars)
    msgs = [item.get("msg", "").lower() for item in err_body["detail"] if isinstance(item, dict)]
    assert any(
        "ensure this value has at most 40 characters" in msg or "length must be less than or equal to 40" in msg
        for msg in msgs
    ), f"Validation messages did not contain expected max‑length hint: {msgs}"
