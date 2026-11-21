import uuid
import requests

BASE_URL = "http://localhost:8000"


def test_update_user_profile():
    # ---------- 1. Register a new user ----------
    register_payload = {
        "email": f"user-{uuid.uuid4()}@example.com",
        "password": "TestPass123",
        "full_name": "Initial Name",
    }
    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup", json=register_payload
    )
    assert register_resp.status_code == 200, f"Signup failed: {register_resp.text}"
    register_data = register_resp.json()
    assert isinstance(register_data, dict)
    assert "email" in register_data and register_data["email"] == register_payload["email"]
    assert "id" in register_data

    # ---------- 2. Obtain access token ----------
    token_payload = {
        "grant_type": "password",
        "username": register_payload["email"],
        "password": register_payload["password"],
        "scope": "",
    }
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token", data=token_payload
    )
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data
    access_token = token_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ---------- 3. Update user profile ----------
    new_email = f"user-{uuid.uuid4()}@example.com"
    update_payload = {"email": new_email, "full_name": "Updated Name"}
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me", json=update_payload, headers=auth_headers
    )
    assert (
        update_resp.status_code == 200
    ), f"Profile update failed: {update_resp.status_code} {update_resp.text}"
    update_data = update_resp.json()
    assert isinstance(update_data, dict)

    # Verify expected fields and values
    assert "email" in update_data, "Response missing 'email'"
    assert "full_name" in update_data, "Response missing 'full_name'"
    assert "id" in update_data, "Response missing 'id'"

    assert update_data["email"] == new_email, "Email was not updated correctly"
    assert (
        update_data["full_name"] == "Updated Name"
    ), "Full name was not updated correctly"

    # Ensure the user ID remains the same as after registration
    assert (
        update_data["id"] == register_data["id"]
    ), "User ID changed after profile update"
