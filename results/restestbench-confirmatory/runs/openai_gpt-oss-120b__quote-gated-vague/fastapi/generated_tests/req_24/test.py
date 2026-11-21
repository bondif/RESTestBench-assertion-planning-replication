import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_user_can_retrieve_self():
    # ---------- Arrange ----------
    # Create a unique user via the public signup endpoint
    email = f"test-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }
    signup_resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)
    assert signup_resp.status_code == 200, "User signup failed"
    user_data = signup_resp.json()
    user_id = user_data["id"]
    assert isinstance(user_id, str), "User ID should be a string"

    # Obtain an access token for the newly created user
    token_payload = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
    }
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=token_payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert token_resp.status_code == 200, "Token request failed"
    access_token = token_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ---------- Act ----------
    # Retrieve the user by ID using the authenticated endpoint
    get_resp = requests.get(f"{BASE_URL}/api/v1/users/{user_id}", headers=auth_headers)

    # ---------- Assert ----------
    # Claim: A user can retrieve himself using his user ID.
    assert get_resp.status_code == 200, "Failed to retrieve user by ID"

    # Claim: The response should contain the expected user data.
    retrieved = get_resp.json()
    assert retrieved["id"] == user_id, "Returned user ID does not match"
    assert retrieved["email"] == email, "Returned email does not match"
