import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_login_and_invalid_uuid_item():
    # Step 1: Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test60@example.com",
        "password": "validpass123"
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    assert signup_response.status_code == 200

    # Step 2: Login to get token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "test60@example.com",
        "password": "validpass123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200
    token_data = login_response.json()
    assert "access_token" in token_data
    access_token = token_data["access_token"]

    # Step 3: Attempt to GET an item with an invalid UUID
    item_url = f"{BASE_URL}/api/v1/items/not-a-uuid"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    item_response = requests.get(item_url, headers=headers)
    assert item_response.status_code == 422
