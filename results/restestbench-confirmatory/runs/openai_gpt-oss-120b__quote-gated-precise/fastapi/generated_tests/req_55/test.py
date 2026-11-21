import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture(scope="function")
def user_token():
    # 1. Register the user
    signup_payload = {
        "email": "test55@example.com",
        "password": "validpass123",
    }
    requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)

    # 2. Log in to obtain an access token
    login_payload = {
        "username": "test55@example.com",
        "password": "validpass123",
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,  # form‑encoded as required by the spec
    )
    token = login_resp.json().get("access_token")
    return token


def test_create_item_with_oversized_description(user_token):
    # 3. Attempt to create an item with a description that is 256 characters long
    oversized_description = "a" * 256  # exactly 256 characters
    item_payload = {
        "title": "Valid Title",
        "description": oversized_description,
    }
    headers = {
        "Authorization": f"Bearer {user_token}",
        "Content-Type": "application/json",
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers=headers,
    )

    # No explicit assertions are made because the planned_assertions list is empty.
    # The test simply exercises the endpoint with the specified input.
    # (The response object is obtained to ensure the request was performed.)
    _ = resp  # placeholder to avoid unused‑variable warnings
