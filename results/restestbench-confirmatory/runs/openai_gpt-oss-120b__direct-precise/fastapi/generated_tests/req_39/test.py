import uuid

import pytest
import requests


@pytest.mark.parametrize("base_url", ["http://localhost:8000"])
def test_user_signup_login_delete_flow(base_url):
    # ---------- 1. Register a new user ----------
    email = f"test_user_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }
    signup_resp = requests.post(
        f"{base_url}/api/v1/users/signup", json=signup_payload, timeout=10
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert isinstance(signup_data, dict)
    assert "email" in signup_data and signup_data["email"] == email
    assert "id" in signup_data and isinstance(signup_data["id"], str)

    # ---------- 2. Obtain access token ----------
    token_url = f"{base_url}/api/v1/login/access-token"
    token_resp = requests.post(
        token_url,
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=10,
    )
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data and isinstance(token_data["access_token"], str)
    access_token = token_data["access_token"]

    # ---------- 3. Delete the authenticated user ----------
    delete_url = f"{base_url}/api/v1/users/me"
    delete_resp = requests.delete(
        delete_url,
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=10,
    )
    assert delete_resp.status_code == 200, f"Delete failed: {delete_resp.text}"
    delete_data = delete_resp.json()
    assert isinstance(delete_data, dict)
    assert delete_data.get("message") == "User deleted successfully"

    # ---------- 4. Verify login with deleted credentials fails ----------
    token_resp_again = requests.post(
        token_url,
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=10,
    )
    # Expect a non‑200 response (commonly 401 or 422)
    assert token_resp_again.status_code != 200, (
        f"Login succeeded unexpectedly after deletion: {token_resp_again.text}"
    )
    # Ensure no access token is returned
    if token_resp_again.headers.get("Content-Type", "").startswith("application/json"):
        resp_json = token_resp_again.json()
        assert "access_token" not in resp_json
