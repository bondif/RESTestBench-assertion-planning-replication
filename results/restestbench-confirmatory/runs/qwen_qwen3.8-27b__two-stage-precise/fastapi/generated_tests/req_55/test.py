import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_login_and_create_item_with_long_description():
    # Step 1: Register a new user
    signup_payload = {
        "email": "test55@example.com",
        "password": "validpass123"
    }
    signup_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload
    )
    assert signup_response.status_code == 200

    # Step 2: Login to get token
    login_data = {
        "username": "test55@example.com",
        "password": "validpass123"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200
    token_data = login_response.json()
    assert "access_token" in token_data
    access_token = token_data["access_token"]

    # Step 3: Attempt to create item with description of exactly 256 characters
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    item_payload = {
        "title": "Valid Title",
        "description": "a" * 256
    }
    item_response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers=headers
    )
    assert item_response.status_code == 422
