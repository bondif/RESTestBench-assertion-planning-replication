import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_invalid_item_creation():
    # Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test63@example.com",
        "password": "validpass123",
    }
    signup_resp = requests.post(signup_url, json=signup_payload)
    assert signup_resp.status_code == 200

    # Log in to obtain an access token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "test63@example.com",
        "password": "validpass123",
    }
    token_resp = requests.post(token_url, data=login_data)
    assert token_resp.status_code == 200
    token_json = token_resp.json()
    assert "access_token" in token_json
    access_token = token_json["access_token"]

    # Attempt to create an item with a null title
    items_url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {access_token}"}
    item_payload = {
        "title": None,
        "description": "Test description",
    }
    item_resp = requests.post(items_url, json=item_payload, headers=headers)
    assert item_resp.status_code == 422
