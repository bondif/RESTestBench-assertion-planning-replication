import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_login_and_create_item_title_too_long():
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test54@example.com",
        "password": "validpass123",
    }
    signup_resp = requests.post(signup_url, json=signup_payload)
    assert signup_resp.status_code == 200, "User registration should succeed with HTTP 200"

    # 2. Log in to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "test54@example.com",
        "password": "validpass123",
        "grant_type": "password",
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert login_resp.status_code == 200, "Login should succeed with HTTP 200"
    login_json = login_resp.json()
    assert "access_token" in login_json, "Login response must contain an access_token"
    token = login_json["access_token"]

    # 3. Attempt to create an item with a title of exactly 256 characters
    create_item_url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    item_payload = {
        "title": "a" * 256,          # 256 characters, exceeds maxLength=255
        "description": "Test description",
    }
    item_resp = requests.post(create_item_url, json=item_payload, headers=headers)
    assert item_resp.status_code == 422, "Creating an item with an over‑long title should return HTTP 422"
