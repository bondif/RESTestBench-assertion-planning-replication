import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str) -> requests.Response:
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }
    return requests.post(url, json=payload)


def _login(email: str, password: str) -> str:
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
    }
    resp = requests.post(url, data=data)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json().get("access_token")
    assert isinstance(token, str) and token, "Missing access token"
    return token


@pytest.mark.parametrize("new_password_length", [129])
def test_update_password_rejects_too_long_new_password(new_password_length):
    # ----- Arrange ---------------------------------------------------------
    email = f"test_{uuid.uuid4().hex}@example.com"
    original_password = "ValidPass123!"
    # Register a new user
    reg_resp = _register_user(email, original_password)
    assert reg_resp.status_code == 200, f"User registration failed: {reg_resp.text}"

    # Obtain auth token
    token = _login(email, original_password)
    headers = {"Authorization": f"Bearer {token}"}

    # Build an overly long new password
    new_password = "a" * new_password_length
    payload = {
        "current_password": original_password,
        "new_password": new_password,
    }

    # ----- Act -------------------------------------------------------------
    url = f"{BASE_URL}/api/v1/users/me/password"
    resp = requests.patch(url, json=payload, headers=headers)

    # ----- Assert -----------------------------------------------------------
    # Expect validation error (422)
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"
    json_body = resp.json()
    assert isinstance(json_body, dict), "Response is not a JSON object"
    assert "detail" in json_body, "Missing 'detail' in validation error response"
    assert isinstance(json_body["detail"], list), "'detail' should be a list"

    # At least one error should refer to the new_password field
    password_errors = [
        err for err in json_body["detail"]
        if isinstance(err, dict) and "loc" in err and "new_password" in err["loc"]
    ]
    assert password_errors, "No validation error reported for 'new_password' field"

    # Optional: check that the error message mentions length limit
    msg_contains_length = any(
        "length" in err.get("msg", "").lower() or "max" in err.get("msg", "").lower()
        for err in password_errors
    )
    assert msg_contains_length, "Error message does not mention length constraint"
