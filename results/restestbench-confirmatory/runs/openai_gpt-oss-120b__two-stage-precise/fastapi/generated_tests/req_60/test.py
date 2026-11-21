import pytest
import requests

BASE_URL = "http://localhost:8000"
SIGNUP_URL = f"{BASE_URL}/api/v1/users/signup"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
INVALID_ITEM_URL = f"{BASE_URL}/api/v1/items/not-a-uuid"

TEST_EMAIL = "test60@example.com"
TEST_PASSWORD = "validpass123"


def test_register_login_and_invalid_item_uuid():
    # 1. Register a new user
    signup_payload = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD,
    }
    signup_resp = requests.post(SIGNUP_URL, json=signup_payload)
    assert signup_resp.status_code == 200, "User registration should succeed"
    signup_json = signup_resp.json()
    # UserPublic object must contain at least 'email' and 'id'
    assert isinstance(signup_json, dict)
    assert signup_json.get("email") == TEST_EMAIL
    assert "id" in signup_json and isinstance(signup_json["id"], str)

    # 2. Log in to obtain an access token
    login_payload = {
        "grant_type": "password",
        "username": TEST_EMAIL,
        "password": TEST_PASSWORD,
    }
    login_resp = requests.post(LOGIN_URL, data=login_payload)
    assert login_resp.status_code == 200, "Login should succeed"
    login_json = login_resp.json()
    # Token object must contain 'access_token'
    assert isinstance(login_json, dict)
    assert "access_token" in login_json and isinstance(login_json["access_token"], str)
    token = login_json["access_token"]

    # 3. Attempt to fetch an item with an invalid UUID
    headers = {"Authorization": f"Bearer {token}"}
    invalid_item_resp = requests.get(INVALID_ITEM_URL, headers=headers)
    assert invalid_item_resp.status_code == 422, "Invalid UUID should trigger a validation error"
