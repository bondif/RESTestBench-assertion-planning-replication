import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_signup_login_and_create_item_with_long_title():
    # Step 1: Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test54@example.com",
        "password": "validpass123"
    }
    signup_response = requests.post(signup_url, json=signup_payload)
    assert signup_response.status_code == 200

    # Step 2: Login to get token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "test54@example.com",
        "password": "validpass123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200
    token_data = login_response.json()
    assert "access_token" in token_data
    access_token = token_data["access_token"]

    # Step 3: Attempt to create item with title of exactly 256 characters
    create_item_url = f"{BASE_URL}/api/v1/items/"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    item_payload = {
        "title": "a" * 256,
        "description": "Test description"
    }
    create_item_response = requests.post(create_item_url, json=item_payload, headers=headers)
    assert create_item_response.status_code == 422
