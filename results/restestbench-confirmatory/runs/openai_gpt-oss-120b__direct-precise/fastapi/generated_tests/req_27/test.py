import uuid
import random
import string

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    return f"user_{uuid.uuid4().hex[:8]}@example.com"


def _random_password(length: int = 12) -> str:
    return "".join(random.choices(string.ascii_lowercase, k=length))


@pytest.mark.parametrize("full_name", ["Test User"])
def test_normal_user_cannot_create_user(full_name):
    # 1. Register a normal user
    reg_email = _random_email()
    reg_password = _random_password()
    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": reg_email,
            "password": reg_password,
            "full_name": full_name,
        },
    )
    assert register_resp.status_code == 200, f"Register failed: {register_resp.text}"
    reg_json = register_resp.json()
    assert isinstance(reg_json, dict)
    assert "email" in reg_json and reg_json["email"] == reg_email
    assert "id" in reg_json and isinstance(reg_json["id"], str)

    # 2. Obtain an access token for the normal user
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": reg_email,
            "password": reg_password,
            "grant_type": "password",
        },
    )
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_json = token_resp.json()
    assert isinstance(token_json, dict)
    assert "access_token" in token_json
    access_token = token_json["access_token"]
    assert isinstance(access_token, str) and len(access_token) > 0

    # 3. Attempt to create another user with the normal‑user token
    new_user_email = _random_email()
    new_user_password = _random_password()
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json={
            "email": new_user_email,
            "password": new_user_password,
        },
        headers={"Authorization": f"Bearer {access_token}"},
    )
    # The API should forbid normal users from creating other users
    assert create_resp.status_code == 403, (
        f"Expected 403 Forbidden, got {create_resp.status_code}: {create_resp.text}"
    )
    # Verify response body is JSON and contains an error detail (optional but strict)
    try:
        err_json = create_resp.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")
    assert isinstance(err_json, dict)
    # FastAPI validation errors are under "detail"
    assert "detail" in err_json, "Expected 'detail' key in error response"
    # Ensure the detail is a list with at least one entry
    assert isinstance(err_json["detail"], list) and len(err_json["detail"]) > 0
