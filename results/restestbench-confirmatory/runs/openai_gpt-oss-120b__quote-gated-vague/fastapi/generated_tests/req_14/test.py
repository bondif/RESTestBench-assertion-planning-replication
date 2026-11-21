import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.mark.parametrize(
    "email,password,full_name",
    [
        (
            f"test_user_{uuid.uuid4().hex[:8]}@example.com",
            "StrongPass123!",
            "Test User",
        )
    ],
)
def test_token_endpoint_returns_user_email(email: str, password: str, full_name: str):
    # ---------- Create a new user (signup) ----------
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert signup_resp.status_code == 200, "User signup should succeed"

    # ---------- Obtain an access token ----------
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert token_resp.status_code == 200, "Login should return an access token"
    token_data = token_resp.json()
    assert "access_token" in token_data, "Response must contain access_token"
    access_token = token_data["access_token"]

    # ---------- Call the test-token endpoint ----------
    test_token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/test-token",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    # Planned assertions
    assert test_token_resp.status_code == 200, "Test token endpoint should respond successfully"
    response_json = test_token_resp.json()
    assert "email" in response_json, "Response must contain the user's email"
    assert response_json["email"] == email, "Returned email should match the logged‑in user"
