import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture
def client():
    """A simple requests session for the tests."""
    with requests.Session() as s:
        yield s


def test_user_signup_login_create_item_validation_error(client):
    """
    1. Register a new user via POST /api/v1/users/signup.
    2. Log in to obtain an access token via POST /api/v1/login/access-token.
    3. Attempt to create an item with an empty title via POST /api/v1/items/
       and verify that the response status is 422.
    """

    # ---------- Step 1: Register ----------
    signup_payload = {
        "email": "test53@example.com",
        "password": "validpass123",
        # "full_name" is optional; omitted intentionally
    }
    signup_resp = client.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
    )
    assert signup_resp.status_code == 200, "User registration should succeed with HTTP 200"

    # ---------- Step 2: Login ----------
    login_payload = {
        "username": "test53@example.com",
        "password": "validpass123",
        # "grant_type" defaults to None; not required for this flow
    }
    login_resp = client.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,  # form‑encoded as required by the spec
    )
    assert login_resp.status_code == 200, "Login should succeed with HTTP 200"
    login_json = login_resp.json()
    assert "access_token" in login_json, "Login response must contain an access_token"

    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # ---------- Step 3: Create Item with Invalid Title ----------
    item_payload = {
        "title": "",                     # Empty string violates minLength=1
        "description": "Test description",
    }
    create_item_resp = client.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers=auth_headers,
    )
    assert create_item_resp.status_code == 422, (
        "Creating an item with an empty title should result in HTTP 422"
    )
