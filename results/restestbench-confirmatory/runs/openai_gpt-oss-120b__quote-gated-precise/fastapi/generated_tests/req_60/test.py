import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_invalid_uuid_returns_422():
    # Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test60@example.com",
        "password": "validpass123"
    }
    signup_resp = requests.post(signup_url, json=signup_payload)
    # Structural precondition: registration should succeed
    assert signup_resp.status_code == 200

    # Login to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "test60@example.com",
        "password": "validpass123",
        "grant_type": "password"
    }
    login_resp = requests.post(login_url, data=login_data)
    # Structural precondition: login should succeed and return a token
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # Attempt to GET an item with an invalid UUID format
    invalid_item_url = f"{BASE_URL}/api/v1/items/not-a-uuid"
    invalid_resp = requests.get(invalid_item_url, headers=auth_headers)

    # The response for the invalid UUID request should have status code 422
    assert invalid_resp.status_code == 422
