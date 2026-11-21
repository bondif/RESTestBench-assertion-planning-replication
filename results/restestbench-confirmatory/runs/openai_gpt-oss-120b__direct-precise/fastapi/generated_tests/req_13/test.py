import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.mark.parametrize(
    "password, wrong_password",
    [("CorrectPass123!", "WrongPass123!")]
)
def test_login_with_incorrect_password(password: str, wrong_password: str) -> None:
    # 1. Register a new user
    email = f"test_user_{uuid.uuid4().hex}@example.com"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=10,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_json = signup_resp.json()
    # Verify response contains expected fields
    assert isinstance(signup_json, dict)
    assert signup_json.get("email") == email
    assert "id" in signup_json and isinstance(signup_json["id"], str)

    # 2. Attempt to obtain an access token with an incorrect password
    login_data = {
        "username": email,
        "password": wrong_password,
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data,
        timeout=10,
    )

    # 3. Verify the response is a 400 with the expected detail message
    assert login_resp.status_code == 400, f"Expected 400, got {login_resp.status_code}: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login error response is not a JSON object"
    assert "detail" in login_json, "Login error response missing 'detail' field"
    assert login_json["detail"] == "Incorrect email or password", (
        f"Unexpected error detail: {login_json['detail']}"
    )
